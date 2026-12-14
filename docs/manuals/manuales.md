# Manuales

## 1. Instalación y despliegue

### Local

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env        # completar credenciales
python manage.py migrate
python manage.py cargar_datos
python manage.py runserver
```

Verificación sin MariaDB:

```bash
bash scripts/verificar.sh
```

### Producción

- MariaDB con `mysqlclient` instalado después de las librerías de desarrollo.
- Variables en `.env`: `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS`, `DB_*`, `MFA_ENCRYPTION_KEY`, `PRODUCCION_SEGURA=1`.
- Gunicorn en `127.0.0.1:8000` bajo `systemd`; Apache como proxy y para estáticos.
- `python manage.py check --deploy` con la configuración real.
- Respaldo de base y de `media/evidencias/`; sincronización de reloj para TOTP.

### Versiones y requisitos
- Python 3.14, Django 6.1, MariaDB 10.x, `mysqlclient`, Gunicorn y Apache.
- Dependencias Python: `requirements.txt` y `requirements-dev.txt`.
- No se requiere Node en ejecución; solo si se reconstruyen estáticos.

### Variables de entorno (nombres, sin valores)
- `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`.
- `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`.
- `MFA_ENCRYPTION_KEY`, `JWT_ACCESS_MINUTES`, `JWT_REFRESH_DAYS`.
- `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL`.
- `USUARIOS_PASSWORD_INICIAL`, `PRODUCCION_SEGURA`, `IOT_DEVICE_TOKEN`.

### Despliegue AWS
- Ver `docs/manuals/despliegue-aws.md` para EC2, Apache, Gunicorn, systemd y MariaDB.
- Ejecutar `python manage.py check --deploy` con el `.env` de producción.
- Respaldar la base y `media/evidencias/`; sincronizar el reloj para TOTP.

### Datos de prueba y capturas
- `python manage.py cargar_datos` carga la semilla idempotente.
- Usar datos sintéticos; no publicar nombres, correos ni RUT reales.
- Las capturas de la versión final van en `docs/entrega/evidencias/` y se referencian desde el informe.

## 2. Manual de usuario

### Funcionario: registrar una actividad

1. Entrar a **Registros → Nuevo** (`/sgr/registros/nuevo/`).
2. Completar fecha, ítem, actividad o solicitud, acción y contacto.
3. Elegir la etapa: preparatoria o ejecutada.
4. Guardar. El sistema muestra el código del registro.
5. Adjuntar evidencia cuando el ítem lo exija o al cerrar el compromiso.

### Funcionario: ver mi avance

1. Abrir **Mi ficha** (`/mi-ficha/`).
2. Elegir el período.
3. Revisar metas, avance, cumplimiento y semáforo.

### Verificador: validar evidencia

1. Abrir **Validaciones → Nueva** o la cola `/tubo/por-verificar/`.
2. Revisar la evidencia.
3. Elegir **aprobar**, **rechazar** o **solicitar corrección**.
4. Escribir la observación y guardar.

La decisión queda con verificador, fecha y resultado. Una evidencia rechazada no suma avance.

### Delegado: revisar la delegación

1. Abrir **Tablero** (`/tablero/`).
2. Ver quién está en rojo, ámbar o verde, y los compromisos vencidos o por vencer.
3. Entrar al detalle del funcionario o del compromiso.

### Consulta

- Solo lectura de tableros e informes de su ámbito. No modifica datos operativos.

## 3. Manual de operador

### Períodos

- Ruta: `/sgr/periodos/`.
- Crear con inicio y término; el sistema calcula los días.
- Ajustar `umbral_minimo` (80 %), `umbral_ambar` (60 %), `tope_total` (150 %) y valores de ajuste.
- Cerrar un período lo vuelve inmutable. Reabrir exige motivo y queda auditado.

### Metas y ponderadores

- Ruta: `/sgr/metas/`.
- Asignar meta y ponderador por período, área e indicador.
- La suma de ponderadores debe ser 100 %; si no, el tablero lo advierte.
- Se puede definir meta por funcionario sobre la base del cargo.
- Valores sin definición oficial se marcan como propuesta y quedan pendientes de validación.

### Parámetros y versionado

- Los cambios rigen desde el período seleccionado.
- Un período cerrado no se modifica sin reapertura.
- El parámetro `version` identifica la configuración aplicada.

### Catálogos y usuarios

- Delegaciones, cargos, territorios, tipos y subatenciones: `/delegaciones/`, `/cargos/`, `/tipos-atencion/`, `/sub-atenciones/`.
- Usuarios y roles: `/usuarios/`, `/roles/`.
- Desactivar en vez de borrar para conservar historia.

### Alertas y auditoría

- Alertas: `python manage.py generar_alertas`; se consultan en `/sgr/alertas/`.
- Auditoría: `RegistroAuditoria` (solo lectura) e historial de estados del tubo.
- Exportaciones: botón **Exportar** en los listados; conserva filtros y fecha de generación.
