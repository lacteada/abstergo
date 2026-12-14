# 00 — Fuente de requisitos (solo PDF)

- Fecha: 2026-12-08
- Alcance: reauditoría SGR
- Regla vigente: **la única fuente de requisitos son los cuatro PDF de `docs/source/`.** Todo documento interno del equipo queda excluido como requisito.

## 1. Qué cuenta como requisito

- `docs/source/contexto.pdf` — contexto institucional, autoridades, delegaciones y énfasis territorial. Aporta contexto y catálogo de delegaciones; no fija requisitos funcionales.
- `docs/source/guia_requerimientos.pdf` — **documento maestro**: RF, RNF, RN, CA, HU, épicas, arquitectura, seguridad, pruebas, entregables y línea base académica §13.1.
- `docs/source/relacion_entre_los_artefactos.pdf` — define **qué artefactos** producir (diagrama de requerimientos, caso de uso general, casos de uso detallados, cuadros de descripción y mapa de trazabilidad). **Sus ejemplos son de "Gestionar Empleados" y son ilustrativos**, no requisitos del SGR.
- `docs/source/descriptor_de_funciones.pdf` — funciones por cargo (7 cargos). **No contiene métricas, metas ni ponderadores.**
- **Modelo del sistema (2026-12-13):** el descriptor lista 7 cargos, pero `delegado` se modela como **rol**, no como cargo. El cargo homónimo se eliminó con la migración `sgr/0013`; el rol `delegado` conserva sus permisos.

Precedencia: RF/RNF/RN formal > HU > CA/descriptor/contexto > criterio. La propia guía lo ordena (p. 3): *"Si una historia contradice un requerimiento formal, prevalece el requerimiento… Las ambigüedades no se resuelven silenciosamente: se documentan como supuestos o consultas al docente."*

## 2. Inventario literal (verificado en el PDF)

- **RF-001 a RF-038**: 38 requisitos, sin huecos. Páginas 6–10.
- **RNF-001 a RNF-018**: 18 requisitos. Páginas 10–11.
- **RN-001 a RN-013**: 13 reglas. Páginas 11–12.
- **CA-01 a CA-10**: 10 criterios integrales. Página 14.
- **HU-01 a HU-31**: 31 historias con Dado/Cuando/Entonces. Páginas 15–26.
- **EP-01 a EP-08**: 8 épicas. Página 15.
- **Actores**: 6 (§3, p. 5).
- **Entidades**: 11 (§8, p. 13).
- **Campos mínimos del registro**: §8.1, p. 13.
- **Línea base académica**: §13.1, p. 27.

## 3. Lo que NO es requisito (excluido explícitamente)

- **RF-039 a RF-060**: no existen en los PDF. Pertenecen a `SGR_Especificacion_Funcional.md` (documento interno).
- **RN-014 a RN-022**: no existen en los PDF.
- **CA-11 a CA-21**: no existen en los PDF.
- **RNF renumerados de la especificación** (p. ej. spec RNF-001 = rendimiento): esquema distinto al de la guía; se ignora.
- **Reglas C1–C10** del correo `Nuevo_Requerimiento_Matriz_SGR.md`: no son requisito formal.
- **`Matriz_SGR_Resumen.md`, `ANALISIS_ABSTERGO.md`, conversiones `.md` y planillas**: datos/ejemplos, no norma.
- **La "presentación fuente"** citada por la guía no está entre los cuatro PDF; lo que solo aparezca allí no se usa como requisito.

Consecuencia: si el código implementa algo que no se deduce de los PDF, se clasifica **EXTRA** (Fase 3), no se traza como requisito.

## 4. Defectos de la fuente (dentro de los PDF)

- **Secciones 10 y 11 ausentes**: la página 14 (sección 9, CA-01..CA-10) salta a la página 15 (sección 12). Faltan "Supuestos, restricciones y decisiones pendientes" y "Trazabilidad con la presentación fuente".
- **RF-008 a RF-015 corruptos** (pp. 7–8; RF-008..011 en p. 7 y RF-012..015 en p. 8): el texto contiene `7ore ta`, `7ore t`, `7ore tapas`, `8ore ta`, `8ore t`, `8ore tapa`, `8ore tapas`. El daño está **en el PDF**, no en la conversión. No se reconstruye por conjetura: se registra como DEC.
- **RN-004** (p. 11): "% de cumplimiento = avance / meta" pero advierte que la presentación lo llama "diferencia". Ambigüedad declarada.
- **RN-005** (p. 11): "El máximo observado es 150 %… deberá confirmarse". No dice si es por ítem, por persona o por área.
- **RN-006** (p. 11): umbral colectivo 80 % "configurable por período o indicador".
- **RN-007** (p. 12): "con tratamiento definido para fecha inicial y final" — **la propia regla no define el conteo de bordes**.
- **RN-008** (p. 12): "Confirmar umbrales".
- **RN-011** (p. 12): "se requiere definición oficial" para −20 % / −30 %.
- **§7.1** (p. 12): semáforo "requiere validación funcional".
- **Descriptor** (p. 1–8): solo funciones; ningún cargo trae metas ni ponderadores.
- **Relación de artefactos** (p. 1–13): plantilla de ejemplo "Gestionar Empleados"; debe adaptarse al SGR.

## 4.1 Páginas no legibles o sin capa de texto

- **guía pp. 7–8**: texto corrupto. RF-008..011 en p. 7; RF-012..015 en p. 8.
- **guía pp. 14–15**: las páginas se leen, pero **falta contenido**: no existen las secciones 10 ni 11.
- **guía p. 5**: Infografía 1 (dibujo; solo se lee el rótulo).
- **guía p. 6**: Infografía 2.
- **guía p. 12**: Infografía 3.
- **guía p. 28**: Infografía 5.
- **contexto p. 5**: 18 palabras y 2 imágenes; el mapa territorial no es texto.
- **relación p. 1**: Imagen 1; p. 2: Imagen 3; p. 4: Imagen 4.
- **relación pp. 11–13**: "Mockups / Prototipos" y las láminas son imágenes; p. 11 tiene 3 palabras, pp. 12–13 no tienen texto.
- **descriptor p. 1**: portada con logo; 24 palabras, legible.
- Todo el resto de los cuatro PDF se extrajo con texto legible.

## 5. Línea base académica §13.1 (está dentro del PDF, por tanto cuenta)

Texto normativo del propio documento maestro (p. 27):

- **Período**: fecha de inicio y término; el sistema calcula días computables; **no se codifica fijo 90 o 91 días**.
- **Cumplimiento**: `avance aprobado / meta del período × 100`; la meta debe ser mayor que cero.
- **Tope**: máximo académico inicial **150 %**, configurable y visible en la parametrización.
- **Ponderación**: `resultado = ponderador × cumplimiento (%) / 100`; la suma de ponderadores debe ser 100 %.
- **Meta esperada al día**: `días computables transcurridos / días computables totales × 100`.
- **Semáforo**: verde `avance ≥ esperado`; ámbar `≥ 60 % del esperado y < esperado`; rojo `< 60 %`.
- **Umbral colectivo**: 80 % como valor inicial configurable.
- **Evidencias**: solo una actividad con validación aprobada aporta al avance; el rechazo conserva motivo e historial.
- **Ajustes**: **no se codifican valores fijos** hasta que exista una regla parametrizada y aprobada.

## 6. Actores, entidades y catálogos de los PDF

**Actores (§3):** Administrador · Coordinador del sistema · Delegado o jefatura · Funcionario · Verificador · Usuario de consulta.

**Entidades (§8):** Delegación · Funcionario · Cargo y función · Período · Meta · Actividad · Compromiso · Evidencia · Validación · Indicador · Auditoría.

**Cargos (descriptor):** Delegado · Gestor Social · Apoyo Administrativo · Organizaciones Comunitarias · Gestor de Compras y Proyectos · Gestión y Planificación · Coordinador de Servicios Comunitarios.

**Delegaciones (contexto §5):** Avenida del Mar · Centro · La Antena · Las Compañías · La Pampa · Rural.

## 7. Cómo se clasificará el código contra esta fuente

- `VERIFIED`: comportamiento y prueba trazables a un RF/RNF/RN/CA/HU del PDF.
- `IMPLEMENTED-UNTESTED`: existe en código, sin prueba.
- `PARTIAL`: cubre parte del enunciado.
- `MISSING`: no existe.
- `DIVERGENT`: existe pero contradice el PDF.
- `EXTRA`: existe y **no se deduce de ningún PDF** (va a `docs/deviations/REGISTER.md`).

Candidatos a EXTRA ya observados en el código, a confirmar en el barrido de Fase 1: tope por ítem de 120 % (los PDF solo fijan 150 % total), límite de 7 registros diarios y cierre semanal el lunes (reglas del correo), exigencia de nombre/teléfono para puntuar, exclusión de actividades cuyo solicitante es el delegado, metas por delegación, módulo IoT, panel `/calidad/` y cartas del tubo.

## 8. Regla operativa

- No se usa `SGR_Especificacion_Funcional.md` para llenar la RTM.
- Cuando una HU contradiga un RF, prevalece el RF y se registra DEC.
- Toda ambigüedad va a `docs/decisions/` como `ASSUMPTION` o `CONSULTA-DOCENTE`.
