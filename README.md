# Abstergo — Sistema de Gestión de Resultados (SGR)

Aplicación Django para la gestión de atención ciudadana de las delegaciones
municipales de La Serena. Los datos viven en una base de datos relacional y el
sistema se administra desde Django Admin y desde un front-end propio con CRUD,
con un dialogo de contexto por delegación.

Repo: https://github.com/lacteada/abstergo

## Inicio rápido

- `make setup` instala dependencias.
- `make migrate` aplica migraciones.
- `make seed` carga datos de demostración.
- `make run` levanta el servidor local.
- `make verify` corre la verificación completa.
- `make help` lista todos los comandos.
- Local usa `config/settings_test.py` con SQLite; para MariaDB, `DJANGO_SETTINGS_MODULE=config.settings make run`.

## Integrantes

- Demian Catalán — demian.catalan02@inacapmail.cl
- Gabriel Egaña — gabriel.egana03@inacapmail.cl
- Sebastián Gilberto — sebastian.gilberto02@inacapmail.cl

## Descripción

El sistema registra la atención entregada a los vecinos, administra las
delegaciones, los usuarios y roles, las metas por territorio y los catálogos de
tipos y sub atenciones. Cada perfil ve y edita solo lo que su rol y su contexto
de delegación autorizan.

Las cuentas se crean **por invitación**: el administrador no define la
contraseña; al crear un usuario, el sistema le envía un correo con un enlace
(vigente por `INVITACION_DIAS`) donde activa la cuenta y fija su clave.

## Estado de cada módulo

| Módulo | Estado | Notas |
|---|---|---|
| Login | Operativo | Ingreso por correo y contraseña, con bloqueo y reactivación |
| Recuperación de contraseña | Operativo | Código de 6 dígitos, vigencia configurable y espera entre reenvíos |
| CRUD Delegaciones | Operativo | Código, nombre, dirección, comuna, responsable y estado |
| CRUD Roles | Operativo | Código, nombre y descripción; permisos según la matriz |
| CRUD Usuarios | Operativo | Rol, delegación principal, delegaciones autorizadas y estado; el alta invita por correo |
| Activación de cuenta | Operativo | El admin no fija la clave: el usuario activa y define su contraseña desde el correo |
| CRUD Ítems y metas | Operativo | Código, nombre, descripción, delegación y estado |
| CRUD Tipo de Atención | Operativo | Código, nombre, descripción y estado |
| CRUD Sub Atención | Operativo | Código, nombre, tipo asociado y estado |
| Ingreso de atención | Operativo | Dependencia tipo → subatención, delegación del contexto e identificador |
| Consulta de registros | Operativo | Ficha de solo lectura en cada mantenedor |
| Exportar a Excel | Operativo | Respeta el filtro y todas las páginas |
| CRUD Organizaciones comunitarias | Operativo | Juntas de vecinos y agrupaciones (OROC), con territorio |
| Matriz SGR | Operativo | Períodos, áreas, indicadores, metas, registros y tablero con semáforo; la actividad se evidencia en el mismo formulario de alta |
| Tubo de trabajo | Operativo | Kanban de tareas por delegación, visible al delegado |
| Dashboard por rol | Operativo | Tableros de delegación, período y ficha de funcionario |
| API v1 (cliente móvil) | Operativo | JWT, CRUD y recuperación; esquema en `/api/docs/` |
| Ley 21.719 | Operativo | ARCOP y consentimientos en `/cumplimiento/`, retención programada y auditoría central |

## Stack

- Python 3.14 · Django 6.1
- MariaDB, driver `mysqlclient`
- `gunicorn` para producción
- `openpyxl` para la exportación a Excel
- `djangorestframework` + JWT para la API

## Requisitos

- Python 3.14
- MariaDB y sus librerías de desarrollo (el orden importa: `mysqlclient`
  compila contra sus headers).

## Instalación

1. Requisitos del sistema:

   ```bash
   sudo pacman -S mariadb        # o el gestor de paquetes de tu distro
   ```

2. Entorno virtual y dependencias:

   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   pip install mysqlclient        # después de instalar MariaDB
   ```

3. Variables de entorno: copiar `.env.example` a `.env` y completar las
   credenciales.

4. Base de datos y datos:

   ```bash
   python manage.py migrate
   python manage.py cargar_datos   # lee datos_nuevos/; reejecutable sin duplicar
   python manage.py runserver
   ```

## Configuración

Toda la configuración sale del `.env` (ver `.env.example`): base de datos,
correo, vigencia del código OTP y espera entre reenvíos, longitud mínima de la
contraseña, y parámetros de la API. Los secretos no se versionan.

## Despliegue

Servicios, configuración y pasos de actualización en
`docs/manuals/despliegue-aws.md`. Resumen: Apache como frontal, gunicorn como
servidor WSGI, MariaDB como base de datos y systemd para mantener el servicio.

## Pruebas

Automatizadas (funcionales y unitarias):

```bash
bash scripts/verificar.sh        # check, migraciones, carga, ruff y pytest
```

El registro histórico de resultados, con requisito, evidencias y el detalle de
la prueba de estrés, está en `docs/verification/pruebas-historicas.md`. El
estado vigente está en `docs/verification/baseline.md`.

Prueba de carga contra el entorno desplegado:

```bash
python scripts/estres.py --url http://18.209.251.129 --ruta /login/ \
    --niveles 5,10,20,40 --duracion 20 --salida docs/verification/pruebas-historicas.md
```

## Datos de relleno

Para volumen (listados, exportación y pruebas de carga) se pueden generar
vecinos de relleno con RUT válidos y únicos. La semilla fija los datos, así que
reejecutar no duplica:

```bash
python manage.py generar_vecinos --cantidad 1000
```

## Estructura

```text
abstergo/
├── config/           settings, urls, wsgi
├── apps/
│   ├── common/       vistas base, formularios, estados, delegaciones, borrado lógico
│   ├── cuentas/      Rol, Usuario, autenticación
│   ├── organizacion/ Delegacion
│   ├── catalogos/    Meta, TipoAtencion, SubAtencion
│   ├── ciudadanos/   Vecino
│   ├── atenciones/   Atencion
│   ├── cumplimiento/ tablas de la Ley 21.719
│   ├── comunidad/    Organizacion (OROC)
│   ├── sgr/          Matriz SGR (períodos, áreas, indicadores, metas, registros)
│   ├── tubo/         TareaTubo (kanban de la delegación)
│   ├── api/          API v1 (DRF)
│   └── panel/        Inicio, contexto de delegación y comando cargar_datos
├── datos_nuevos/     JSON de importación, uno por entidad
├── templates/        armazón, listados, formularios, consulta y acceso
├── static/           css, js, img
├── scripts/          verificar.sh, estres.py
└── docs/             fuente, arquitectura, requisitos, UX, verificación y entrega
```

## Documentación

El índice completo está en `docs/README.md`.

- `docs/source/` — los cuatro PDF normativos, sus extracciones y el material del cliente.
- `docs/requirements/` — fuente de requisitos, artefactos y descriptor de cargos.
- `docs/architecture/` — arquitectura, modelo de datos, reglas de cálculo y detalle técnico.
- `docs/ux/` — mapa de roles, navegación, contratos de pantalla y criterios de demo.
- `docs/verification/` — baseline, confirmación de requisitos, pruebas históricas y seguridad.
- `docs/entrega/` — checklist, auditoría, workflow de IA y verificación manual de la demo.
- `docs/manuals/` — manuales de uso, instalación y despliegue AWS.
- `docs/planning/` — Planner, defensa EVA3, prompts y material histórico.
