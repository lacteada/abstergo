# AGENTS.md — Operación de `abstergo`

Guía para que el agente trabaje este proyecto de punta a punta: el usuario
escribe el cambio, el agente lo implementa, lo verifica, hace commit, lo sube y
lo despliega. **Pero nada se cierra sin pasar la verificación.**

---

## 1. Autonomía

Cuando el usuario pide un cambio en este proyecto:

- Impleméntalo directamente; no propongas un plan antes de actuar. Hazlo y
  reporta lo que quedó.
- El trabajo no está cerrado hasta que `bash scripts/verificar.sh` pase: el
  cierre lo decide la máquina, no tu vista en el navegador.
- Antes de actuar, declara qué requisito toca el cambio y qué documento
  actualiza (ver `PLAN.md`, secciones 5 y 6).
- Haz `commit` y `push` a `main` sin preguntar.
- Despliega en AWS (sección 6) y verifica en vivo (sección 7).
- Termina con un resumen corto: qué cambió, qué se verificó y el hash del commit.
- Esta guía **anula** las reglas generales de "pedir confirmación" para este
  repositorio. Sí se mantiene: no ejecutar `sudo` en la máquina local (solo
  dentro del AWS, ver sección 6).

---

## 2. Contexto del proyecto

- Arquitectura global del sistema: `~/SYSTEM_ARCHITECTURE.md`.
- Ruta local: `~/code/ina/backend/abstergo` (Django 6.1 + MariaDB).
- Repositorio: `https://github.com/lacteada/abstergo.git`, rama `main`.
- Plan rector: `PLAN.md` (big picture, esqueleto, requisitos y su estado).
- Cliente Android relacionado: `~/AndroidStudioProjects/PROYECTOPENKA`.
- Front con framework institucional (`static/css/frameworkV1.css` +
  `institucional.css`), SweetAlert2 vendorizado, sin Bootstrap.
- Datos en `datos_nuevos/` (JSON). Carga con `python manage.py cargar_datos`
  (idempotente).
- Documentación: el índice es `docs/README.md`; la fuente normativa es `docs/source/` y el detalle técnico vive en `docs/architecture/`.
- Toda modificación de contratos API o modelos **requiere actualizar la documentación** (`docs/architecture/documento-tecnico.md`, `PLAN.md`) antes de cerrar la tarea.

**Configuración relacionada**
- `config/settings.py` lee todo del `.env`.
- `AUTH_USER_MODEL = "cuentas.Usuario"` (correo como identificador).
- Borrado lógico en `apps/common/soft_delete.py`.

---

## 3. Convenciones

- Responder en español, formato vertical: encabezado en **negrita** y viñetas de
  un punto por línea. Sin párrafos largos ni tablas.
- Preferir editar en sitio sobre crear archivos nuevos.
- Sin `sudo` en la máquina local: lo que lo requiera se entrega como texto.
- Mantener `docs/README.md` y los documentos de `docs/` al día cuando un cambio
  contradiga lo escrito ahí.
- No tocar el repositorio `Abstergo2` ni sus datos.
- Nunca commitear secretos: van en `.env` (ignorado).

---

## 4. Ciclo de trabajo

1. **Implementar** el cambio.
2. **Verificar local** (sección 5): `check`, migraciones, smoke.
3. **Commit y push** a `main`.
4. **Desplegar** en AWS (sección 6).
5. **Verificar en vivo** (sección 7).

Si el cambio toca modelos, el paso 2 genera las migraciones y el paso 6 las
aplica. Si solo toca plantillas o estáticos, el paso 6 igual corre para recargar.

---

## 5. Verificación local (sin MariaDB)

- `make verify` o `bash scripts/verificar.sh`.
- Usa `config/settings_test.py`: SQLite temporal y correo en memoria; no necesita MariaDB.
- Para pasos sueltos: `make check`, `make lint`, `make test`.
- `make run`, `make migrate` y `make seed` usan `config.settings_test` por defecto; se puede sobreescribir con `DJANGO_SETTINGS_MODULE=config.settings`.
- No hay gates caseros de tamaño, trazabilidad ni presupuesto CSS en la puerta.

---

## 6. Despliegue en AWS

- Host: `18.209.251.129`, usuario `ec2-user`, llave `~/.ssh/abstergo-key.pem`.
- Proyecto: `/home/ec2-user/abstergo`; venv: `/home/ec2-user/abstergo/venv`.
- Servicio: `abstergo.service` (systemd → gunicorn en `127.0.0.1:8000`).
- Apache: `ProxyPass /` a gunicorn; sirve `/static/` desde
  `/var/www/abstergo-static/` (de `root`).
- `sudo` sin clave disponible dentro del AWS.

```bash
ssh -i ~/.ssh/abstergo-key.pem ec2-user@18.209.251.129 '
cd ~/abstergo && \
git pull --ff-only origin main && \
~/abstergo/venv/bin/pip install -q -r requirements.txt && \
~/abstergo/venv/bin/python manage.py check && \
~/abstergo/venv/bin/python manage.py migrate --noinput && \
~/abstergo/venv/bin/python manage.py collectstatic --noinput && \
sudo -n cp -a ~/abstergo/staticfiles/. /var/www/abstergo-static/ && \
sudo -n systemctl restart abstergo && \
echo DESPLEGADO
'
```

- El `cp` a `/var/www/abstergo-static/` es obligatorio cuando cambian estáticos:
  `collectstatic` escribe en `~/abstergo/staticfiles`, pero Apache sirve desde el
  directorio de `root`.
- El reinicio del servicio se hace con `sudo -n systemctl restart abstergo`
  (recarga limpia). Alternativa sin sudo: `kill -HUP <master de gunicorn>`.

---

## 7. Verificación en vivo

```bash
for u in /login/ /privacidad/ /static/js/mensajes.js /static/css/institucional.css; do
  printf "%-40s -> %s\n" "$u" \
    "$(curl -sk -o /dev/null -w '%{http_code}' --max-time 15 https://18.209.251.129$u)"
done
```

- La producción **fuerza HTTPS**: el `.env` lleva `PRODUCCION_SEGURA=1` y el vhost
  443 envía `RequestHeader set X-Forwarded-Proto "https"`. Por `http://` las rutas
  responden `301` hacia `https://`.
- Por `https://` se espera `200` en las públicas. `/admin/` y `/atenciones/crear/`
  dan `302` sin sesión.
- El certificado es autofirmado de desarrollo (`abstergo-dev.crt`): el navegador
  avisa; en `curl` usa `-k`.
- Si un estático sigue con la versión vieja o da `404`, faltó el `cp` con sudo.

---

## 8. Reglas de datos

- Los datos son ficticios y regenerables desde `datos_nuevos/`.
- Si un cambio de modelo altera la forma de un campo ya cargado, **no** recargues
  a ciegas: escribe una migración de datos que transforme lo existente (ver
  `apps/ciudadanos/migrations/0003_normalizar_rut.py` y
  `apps/cuentas/migrations/0003_rellenar_rol_codigo.py`).
- `cargar_datos` se indexa por llave única (roles por `codigo`, vecinos por
  `rut`): mantener el JSON alineado con esas llaves para que sea idempotente.
- Las tablas de la ley se administran solo desde el Admin.

---

## 9. Límites

- No tocar `Abstergo2` ni otros repositorios.
- No ejecutar `sudo` en la máquina local.
- No commitear `.env`, llaves ni datos sensibles.
- No borrar datos del AWS sin que el usuario lo pida.

---

## 10. Pendientes conocidos

- Estado y pendientes del proyecto (qué falta y cómo se verifica): `PLAN.md`.
- `STATIC_ROOT` apunta a `~/abstergo/staticfiles`, por eso el `cp` con sudo en
  cada despliegue. Se puede mover a `/var/www/abstergo-static` por `.env` y dar
  permisos a `ec2-user` para eliminar ese paso.

---

## 11. Principios del proyecto: simplicidad primero

Regla rectora del código. Si algo de lo anterior entra en duda, gana esta
sección.

- **La menor complejidad que resuelva el problema.** Si hay dos caminos y uno es
  más simple, ese.
- **POO de verdad**: cada clase con una responsabilidad. Si hace dos cosas, se
  parte en dos.
- **DRY**: una sola fuente por regla. Si una regla vive en dos lugares, ya está
  mal (ejemplo correcto: `apps/common/permisos.py`).
- **Menos líneas con más propósito**: lo que se repite tres veces se abstrae; lo
  que se usa una vez, no.
- **Sin dependencias nuevas** si la biblioteca estándar alcanza.
- **Documentación corta y representable**: cada pieza se explica en una frase y
  se dibuja en un diagrama. Si no se puede explicar, el problema es el código.

**El límite, para no equivocarnos**
- "Menos líneas" no es comprimir: una función que hace cinco cosas no es simple,
  es confusa.
- La claridad manda sobre el ingenio. Si el código corto necesita un comentario
  para entenderse, no era corto.
- Simplicidad **no** es menos verificación: `scripts/verificar.sh` sigue siendo
  obligatorio para cerrar un cambio.

**Interfaz (opcional)**
- La galería `/ui/` y `scripts/verificar_ui.py` siguen disponibles como ayuda visual, pero **no bloquean** `verificar.sh`.
- Reutilizar componentes y tokens sigue siendo preferible; no es una regla de cierre.

**Trazabilidad (opcional)**
- `scripts/trazabilidad.py` puede generar el tablero cuando se pida; no es requisito de la puerta ni del commit.
- El CSV de commits no bloquea el trabajo.

**Modularidad (preferencia, no gate)**
- Preferir módulos pequeños y una responsabilidad por módulo.
- Si un archivo se vuelve difícil de leer, se puede partir; **no hay tope de líneas**.
- Los paquetes actuales (`lenguaje`, `permisos`, `shells`, `informes`, `sgr/forms`, `views_metas`) son referencia, no una regla de bloqueo.
- El vocabulario del cliente vive en `apps/common/lenguaje.py`; los permisos, en `apps/common/permisos/`.
