"""Siembra la demostración de Diciembre 2026 en la delegación Centro.

Deja el período con sus fechas correctas, las áreas en Centro con responsable,
metas ponderadas al 100 %, y movimientos que cumplen la meta al día en forma
completa o parcial: actividades, atenciones, cartas y compromisos en el tubo.

Está pensado para AWS. En local exige `--forzar`, para no llenar la base de
desarrollo por accidente. Sin `--confirmar` solo muestra el plan.
"""

from datetime import date, timedelta

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from apps.atenciones.models import Atencion
from apps.catalogos.models import SubAtencion, TipoAtencion
from apps.ciudadanos.models import Vecino
from apps.cuentas.models import Usuario
from apps.organizacion.models import Delegacion
from apps.sgr.models import Area, Evidencia, MetaIndicador, Periodo, RegistroGestion, Validacion
from apps.tubo.models import Carta, TareaTubo

NOMBRE_PERIODO = "Diciembre 2026"
INICIO_PERIODO = date(2026, 12, 1)
TERMINO_PERIODO = date(2026, 12, 31)
DIAS_PERIODO = 31
# Responsable para las áreas que quedaron sin dueño tras limpiar usuarios.
RESPONSABLES = {
    "area-01": "demian.catalan02@inacapmail.cl",
    "area-05": "debug.coordinador@inacapmail.cl",
    "area-06": "debug.delegado@inacapmail.cl",
    "area-07": "debug.consulta@inacapmail.cl",
}
# Cuánto de la meta al día se cumple por área: 1 = al día, 0,4 = atrasada.
CUMPLIMIENTO = {
    "area-01": 1.0,
    "area-02": 1.0,
    "area-03": 0.85,
    "area-04": 0.70,
    "area-05": 0.55,
    "area-06": 0.40,
    "area-07": 0.25,
}


class Command(BaseCommand):
    help = "Siembra el período Diciembre 2026 en Centro con metas y movimientos."

    def add_arguments(self, parser):
        parser.add_argument(
            "--confirmar",
            action="store_true",
            help="Escribe los datos. Sin esto solo muestra el plan.",
        )
        parser.add_argument(
            "--forzar",
            action="store_true",
            help="Permite ejecutarlo con DEBUG=True (desarrollo local).",
        )

    def handle(self, *args, **opciones):
        if settings.DEBUG and not opciones["forzar"]:
            raise CommandError(
                "Este comando siembra datos de demostración. En AWS corre sin "
                "--forzar; en local úsalo solo con --forzar."
            )
        centro = Delegacion.objects.filter(codigo="centro").first()
        if centro is None:
            raise CommandError("No existe la delegación Centro.")
        areas = list(Area.objects.all().order_by("codigo"))
        if not areas:
            raise CommandError("No hay áreas SGR. Carga los datos base primero.")

        periodo = Periodo.objects.filter(nombre=NOMBRE_PERIODO).first()
        if periodo is None and not opciones["confirmar"]:
            raise CommandError(
                f"No existe el período {NOMBRE_PERIODO!r}; créalo con --confirmar."
            )
        metas = (
            list(
                MetaIndicador.objects.filter(periodo=periodo).select_related(
                    "area", "indicador"
                )
            )
            if periodo
            else []
        )

        hoy = timezone.localdate()
        transcurridos = min(max((hoy - INICIO_PERIODO).days + 1, 0), DIAS_PERIODO)
        fraccion = transcurridos / DIAS_PERIODO
        if not opciones["confirmar"]:
            self.stdout.write(
                f"{periodo.nombre}: {periodo.inicio} a {periodo.termino} · "
                f"fracción {fraccion:.2f} · {len(areas)} áreas · {len(metas)} metas"
            )
            self.stdout.write("  se corregirá a 2026-12-01 → 2026-12-31 (31 días)")
            self.stdout.write("  las áreas pasarán a Centro y se completarán sus responsables")
            for meta in metas:
                objetivo = float(meta.meta) * fraccion * CUMPLIMIENTO.get(
                    meta.area.codigo, 0.5
                )
                self.stdout.write(
                    f"  {meta.area.codigo} {meta.indicador.codigo}: "
                    f"objetivo {objetivo:.1f} de meta {meta.meta}"
                )
            self.stdout.write(
                self.style.WARNING("Simulación: no se escribió nada. Agrega --confirmar.")
            )
            return

        if periodo is None:
            periodo = self._periodo()
            metas = []
        if not metas:
            raise CommandError("El período no tiene metas de indicador.")

        with transaction.atomic():
            self._corregir_periodo(periodo)
            self._responsables(areas)
            self._areas_en_centro(areas, centro)
            metas = list(
                MetaIndicador.objects.filter(periodo=periodo).select_related(
                    "area", "indicador"
                )
            )
            creados = self._registros(periodo, metas, hoy, fraccion)
            atenciones = self._atenciones(centro, areas, hoy)
            cartas = self._cartas(centro, areas, hoy)
            tareas = self._compromisos(centro, areas, atenciones, cartas, metas, hoy)
        self.stdout.write(
            self.style.SUCCESS(
                f"SEMBRADO · {creados} registros · {len(atenciones)} atenciones · "
                f"{len(cartas)} cartas · {len(tareas)} compromisos"
            )
        )

    def _periodo(self):
        return Periodo.objects.create(
            nombre=NOMBRE_PERIODO,
            codigo="dic-2026",
            inicio=INICIO_PERIODO,
            termino=TERMINO_PERIODO,
            dias=DIAS_PERIODO,
            situacion="abierto",
        )

    def _corregir_periodo(self, periodo):
        periodo.inicio = INICIO_PERIODO
        periodo.termino = TERMINO_PERIODO
        periodo.dias = DIAS_PERIODO
        periodo.situacion = "abierto"
        periodo.save(update_fields=["inicio", "termino", "dias", "situacion"])

    def _usuario(self, correo):
        return Usuario.objects.filter(email=correo).first()

    def _responsables(self, areas):
        for area in areas:
            if area.responsable_id:
                continue
            correo = RESPONSABLES.get(area.codigo)
            if correo:
                area.responsable = self._usuario(correo)
                area.save(update_fields=["responsable"])

    def _areas_en_centro(self, areas, centro):
        for area in areas:
            cambios = []
            if area.delegacion_id != centro.pk:
                area.delegacion = centro
                cambios.append("delegacion")
            if area.estado != "activo":
                area.estado = "activo"
                cambios.append("estado")
            if cambios:
                area.save(update_fields=cambios)

    def _registros(self, periodo, metas, hoy, fraccion):
        creados = 0
        for meta in metas:
            factor = CUMPLIMIENTO.get(meta.area.codigo, 0.5)
            objetivo = max(1, round(float(meta.meta) * fraccion * factor))
            funcionario = meta.funcionario or meta.area.responsable
            if funcionario is None:
                continue
            partes = [objetivo // 2, objetivo - objetivo // 2]
            for posicion, cantidad in enumerate(partes):
                if cantidad <= 0:
                    continue
                fecha = hoy - timedelta(days=posicion)
                if fecha < periodo.inicio:
                    fecha = periodo.inicio
                RegistroGestion.objects.create(
                    fecha=fecha,
                    area=meta.area,
                    indicador=meta.indicador,
                    funcionario=funcionario,
                    cantidad=cantidad,
                    detalle=f"Demostración {periodo.nombre}",
                    estado="aprobada",
                    puntua=True,
                )
                creados += 1
        return creados

    def _vecinos(self, centro):
        vecinos = list(Vecino.objects.filter(territorio=centro)[:8])
        if vecinos:
            return vecinos
        for numero in range(1, 7):
            vecinos.append(
                Vecino.objects.create(
                    nombre=f"Vecino Demostración {numero}",
                    rut=f"90000{numero:02d}-{numero}",
                    territorio=centro,
                    direccion="Pasaje Demostración",
                    telefono="+56912345678",
                )
            )
        return vecinos

    def _tipos(self):
        tipos = list(TipoAtencion.objects.all()[:6])
        if not tipos:
            tipos = [
                TipoAtencion.objects.create(nombre=nombre)
                for nombre in ("Orientación", "Social", "Trámites", "Emergencia")
            ]
        subs = list(SubAtencion.objects.all()[:6])
        return tipos, subs

    def _atenciones(self, centro, areas, hoy):
        vecinos = self._vecinos(centro)
        tipos, subs = self._tipos()
        funcionarios = [area.responsable for area in areas if area.responsable_id]
        if not funcionarios:
            raise CommandError("Las áreas no tienen responsable para sembrar atenciones.")
        estados = ("ingresada", "en_proceso", "cerrada", "derivada")
        creadas = []
        for numero in range(12):
            creadas.append(
                Atencion.objects.create(
                    vecino=vecinos[numero % len(vecinos)],
                    tipo_atencion=tipos[numero % len(tipos)],
                    sub_atencion=subs[numero % len(subs)] if subs else None,
                    delegacion=centro,
                    funcionario=funcionarios[numero % len(funcionarios)],
                    fecha=timezone.now() - timedelta(days=numero % 5),
                    motivo=f"Atención de demostración {numero + 1}",
                    estado=estados[numero % len(estados)],
                    canal="presencial",
                )
            )
        return creadas

    def _cartas(self, centro, areas, hoy):
        encargados = [area.responsable for area in areas if area.responsable_id]
        asuntos = (
            "Solicitud de poda de árboles",
            "Felicitación al equipo territorial",
            "Reclamo por luminarias",
            "Convenio con junta de vecinos",
            "Visita a organización comunitaria",
            "Respuesta a solicitud ciudadana",
        )
        return [
            Carta.objects.create(
                asunto=asunto,
                tipo="correspondencia",
                destinatario="delegado",
                remitente="Dirección de Desarrollo Comunitario",
                fecha=hoy - timedelta(days=numero),
                encargado=encargados[numero % len(encargados)],
                delegacion=centro,
                estado="en_proceso" if numero % 2 else "finalizada",
            )
            for numero, asunto in enumerate(asuntos)
        ]

    def _compromisos(self, centro, areas, atenciones, cartas, metas, hoy):
        responsables = [area.responsable for area in areas if area.responsable_id]
        estados = (
            ["ingresada"] * 3
            + ["pendiente"] * 3
            + ["en_proceso"] * 3
            + ["por_verificar"] * 2
            + ["realizada"]
        )
        tareas = []
        for numero, estado in enumerate(estados):
            tarea = TareaTubo.objects.create(
                titulo=f"Compromiso de demostración {numero + 1}",
                descripcion="Compromiso sembrado para la visualización de Diciembre 2026.",
                delegacion=centro,
                responsable=responsables[numero % len(responsables)],
                estado=estado,
                fecha_compromiso=hoy + timedelta(days=(numero % 5) + 1),
                atencion=atenciones[numero % len(atenciones)] if numero % 3 == 0 else None,
                carta=cartas[numero % len(cartas)] if numero % 4 == 0 else None,
                meta_indicador=metas[numero % len(metas)] if numero == 4 else None,
                orden=numero,
            )
            tareas.append(tarea)

        verificador = self._usuario("debug.verificador@inacapmail.cl")
        for tarea in tareas:
            if tarea.estado == "por_verificar":
                Evidencia.objects.create(
                    compromiso=tarea,
                    autor=tarea.responsable,
                    vinculo="https://example.com/evidencia-diciembre.pdf",
                    tipo="Vínculo",
                )
            elif tarea.estado == "realizada" and verificador is not None:
                evidencia = Evidencia.objects.create(
                    compromiso=tarea,
                    autor=tarea.responsable,
                    vinculo="https://example.com/evidencia-aprobada.pdf",
                    tipo="Vínculo",
                )
                Validacion.objects.create(
                    evidencia=evidencia,
                    verificador=verificador,
                    decision="aprobada",
                    observacion="Evidencia revisada en la demostración.",
                )
        return tareas
