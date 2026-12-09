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
