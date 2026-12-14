#!/usr/bin/env bash
# Verificación reproducible de abstergo.
# Corre sobre un SQLite temporal fuera del repo: la máquina local no tiene MariaDB.
set -euo pipefail

cd "$(dirname "$0")/.."
RAIZ="$PWD"
SCRATCH="$(mktemp -d)"
trap 'rm -rf "$SCRATCH"' EXIT

export DJANGO_SETTINGS_MODULE=config.settings_test
export TEST_DB="$SCRATCH/verif.sqlite3"
export TEST_MEDIA="$SCRATCH/media"

# Un clon limpio (CI) no tiene .env, y sin SECRET_KEY la configuración revienta.
# La verificación aporta valores de prueba y manda el correo a la consola.
export SECRET_KEY="verificacion-sin-secreto"
export MAILER_BACKEND="django.core.mail.backends.console.EmailBackend"
export USUARIOS_PASSWORD_INICIAL="Clave.Verificacion1"

PY="$RAIZ/venv/bin/python"
[ -x "$PY" ] || PY="$(command -v python3)"

paso() { printf '\n== %s ==\n' "$1"; }

paso "check"
"$PY" manage.py check
paso "check --deploy (errores)"
LLAVE_MFA="$("$PY" -c 'from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())')"
PRODUCCION_SEGURA=1 \
  MFA_ENCRYPTION_KEY="$LLAVE_MFA" \
  MAILER_BACKEND="django.core.mail.backends.smtp.EmailBackend" \
  EMAIL_HOST="localhost" \
  "$PY" manage.py check --deploy --fail-level ERROR

paso "migraciones sin cambios pendientes"
"$PY" manage.py makemigrations --check --dry-run

paso "migrate"
"$PY" manage.py migrate --noinput

paso "carga de datos"
"$PY" manage.py cargar_datos

if "$PY" -m ruff --version >/dev/null 2>&1; then
  paso "ruff"
  "$PY" -m ruff check .
else
  paso "ruff (no instalado, se omite)"
fi

paso "accesibilidad de plantillas"
"$PY" scripts/verificar_accesibilidad.py

if "$PY" -c "import pytest" 2>/dev/null; then
  paso "pytest"
  "$PY" -m pytest -q
else
  paso "pytest (no instalado, se omite)"
fi

paso "smoke de rutas y de la API"
"$PY" - <<'PY'
import os, django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings_test")
django.setup()
from django.test.utils import setup_test_environment
setup_test_environment()
from django.contrib.auth import get_user_model
from django.test import Client
from apps.cuentas.models import RecuperacionPassword, Rol

U = get_user_model()
u, _ = U.objects.get_or_create(email="admin@test.cl",
    defaults={"first_name": "A", "last_name": "B",
              "is_staff": True, "is_superuser": True})
u.set_password("Clave.123"); u.save()

c = Client()
c.post("/login/", {"username": "admin@test.cl", "password": "Clave.123"}, follow=True)
for ruta in ["/", "/delegaciones/", "/cargos/", "/territorios/", "/usuarios/", "/roles/",
             "/metas/", "/tipos-atencion/", "/sub-atenciones/", "/vecinos/",
             "/atenciones/", "/atenciones/crear/",
             "/organizaciones/", "/sgr/", "/sgr/global/", "/sgr/periodos/", "/sgr/registros/",
             "/sgr/evidencias/", "/sgr/validaciones/", "/sgr/ausencias/",
             "/sgr/comentarios/", "/sgr/alertas/",
             "/tubo/", "/tubo/tareas/", "/tubo/agenda/", "/tubo/cartas/", "/tubo/cartas/kanban/",
             "/tubo/por-verificar/", "/tablero/", "/periodo/", "/mi-ficha/",
             "/cumplimiento/solicitudes/", "/cumplimiento/consentimientos/",
             "/casos/", "/casos/llamadas/", "/ui/", "/admin/"]:
    assert c.get(ruta).status_code == 200, ruta

# API v1: esquema, login por token, y las rutas del contrato en inglés.
assert c.get("/api/schema/").status_code == 200, "schema"
esquema = c.get("/api/schema/").content.decode()
for ruta_api in ["/api/v1/auth/recover/", "/api/v1/auth/verify/",
                 "/api/v1/auth/new-password/", "/api/v1/auth/register/",
                 "/api/v1/positions/", "/api/v1/territories/",
                 "/api/v1/neighbors/", "/api/v1/cases/",
                 "/api/v1/community-organizations/", "/api/v1/sgr-periods/",
                 "/api/v1/sgr-records/", "/api/v1/tasks/",
                 "/api/v1/evidence/", "/api/v1/validations/",
                 "/api/v1/social-cases/",
                 "/api/v1/comments/", "/api/v1/alerts/"]:
    assert ruta_api in esquema, ruta_api

# Acciones nuevas del kanban móvil: cerrar y verificar un compromiso.
assert "/api/v1/tasks/{id}/close/" in esquema, "cierre de compromiso"
assert "/api/v1/tasks/{id}/review/" in esquema, "verificación de compromiso"

a = Client()
r = a.post("/api/v1/auth/login/", {"email": "admin@test.cl", "password": "Clave.123"})
assert r.status_code == 200, ("login api", r.status_code)
auth = {"HTTP_AUTHORIZATION": f"Bearer {r.json()['access']}"}
assert a.get("/api/v1/auth/me/", **auth).status_code == 200, "me"
assert a.get("/api/v1/neighbors/").status_code == 401, "neighbors sin token"
assert a.get("/api/v1/neighbors/", **auth).status_code == 200, "neighbors con token"

# El contrato está en inglés.
perfil = a.get("/api/v1/auth/me/", **auth).json()
assert perfil["role_code"] == "admin", perfil.get("role_code")
assert "users" in perfil["read_modules"], perfil.get("read_modules")
assert {"tasks", "community", "sgr", "sgr_records"} <= set(perfil["read_modules"]), perfil.get("read_modules")
vecino = a.get("/api/v1/neighbors/", **auth).json()["results"][0]
assert set(vecino) >= {"name", "rut", "address", "phone", "territory",
                       "management_type", "status"}, sorted(vecino)

# Permisos por rol: cuenta sin permisos (consulta), delegado y funcionario.
rol, _ = Rol.objects.get_or_create(codigo="consulta", defaults={"nombre": "CONSULTA"})
u2, _ = U.objects.get_or_create(email="consulta@test.cl",
    defaults={"first_name": "C", "last_name": "D"})
u2.rol = rol; u2.set_password("Clave.123"); u2.is_active = True; u2.save()

b = Client()
rb = b.post("/api/v1/auth/login/", {"email": "consulta@test.cl", "password": "Clave.123"})
assert rb.status_code == 200, ("login consulta", rb.status_code)
authb = {"HTTP_AUTHORIZATION": f"Bearer {rb.json()['access']}"}
assert b.get("/api/v1/neighbors/", **authb).status_code == 403, "consulta no lee vecinos"
assert b.post("/api/v1/neighbors/", {}, **authb).status_code == 403, "consulta no escribe"
assert b.get("/api/v1/users/", **authb).status_code == 403, "consulta no ve usuarios"
b.post("/login/", {"username": "consulta@test.cl", "password": "Clave.123"}, follow=True)
assert b.get("/usuarios/").status_code == 403, "web: usuarios prohibido"
assert b.get("/vecinos/").status_code == 403, "web: vecinos prohibido para consulta"
assert b.get("/ui/").status_code == 403, "web: galeria solo para perfiles internos"
perfil2 = b.get("/api/v1/auth/me/", **authb).json()
assert perfil2["role_code"] == "consulta", perfil2.get("role_code")
assert set(perfil2["read_modules"]) == {"alerts", "community", "sgr", "sgr_records"}, perfil2.get("read_modules")
assert len(perfil2["write_modules"]) == 0, "consulta sin modulos de escritura"

# Rol Delegado: ve vecinos, gestiona atenciones y gestiona usuarios de su delegacion
rol_del, _ = Rol.objects.get_or_create(codigo="delegado", defaults={"nombre": "DELEGADO"})
u_del, _ = U.objects.get_or_create(email="delegado@test.cl",
    defaults={"first_name": "Del", "last_name": "Egago"})
u_del.rol = rol_del; u_del.set_password("Clave.123"); u_del.is_active = True; u_del.save()
cdel = Client()
cdel.post("/login/", {"username": "delegado@test.cl", "password": "Clave.123"}, follow=True)
assert cdel.get("/").status_code == 200, "panel del delegado"
assert cdel.get("/vecinos/").status_code == 200, "delegado ve vecinos"
assert cdel.get("/atenciones/").status_code == 200, "delegado ve atenciones"
assert cdel.get("/atenciones/crear/").status_code == 200, "delegado crea atencion"
assert cdel.get("/usuarios/").status_code == 403, "delegado ya no gestiona usuarios"
assert cdel.get("/delegaciones/").status_code == 403, "delegado no ve delegaciones globales"
assert cdel.get("/roles/").status_code == 403, "delegado no ve roles"
assert cdel.get("/organizaciones/").status_code == 200, "delegado ve organizaciones"
assert cdel.get("/tubo/").status_code == 200, "delegado ve el tubo de trabajo"
assert cdel.get("/sgr/").status_code == 403, "delegado no configura la matriz SGR"

# Rol Coordinador (supervisor): lectura total y CRUD de metas
rol_coord, _ = Rol.objects.get_or_create(codigo="coordinador", defaults={"nombre": "COORDINADOR"})
u_coord, _ = U.objects.get_or_create(email="coordinador@test.cl",
    defaults={"first_name": "Co", "last_name": "Ordinador"})
u_coord.rol = rol_coord; u_coord.set_password("Clave.123"); u_coord.is_active = True; u_coord.save()
cc = Client()
cc.post("/login/", {"username": "coordinador@test.cl", "password": "Clave.123"}, follow=True)
assert cc.get("/vecinos/").status_code == 200, "coordinador ve vecinos"
assert cc.get("/atenciones/").status_code == 200, "coordinador ve atenciones"
assert cc.get("/roles/").status_code == 200, "coordinador ve roles (lectura)"
assert cc.post("/atenciones/crear/", {}).status_code == 403, "coordinador no crea (solo lectura)"

# Rol Funcionario: ve vecinos y gestiona atenciones
rol_func, _ = Rol.objects.get_or_create(codigo="funcionario", defaults={"nombre": "FUNCIONARIO"})
u_func, _ = U.objects.get_or_create(email="funcionario@test.cl",
    defaults={"first_name": "Fun", "last_name": "Cionario"})
u_func.rol = rol_func; u_func.set_password("Clave.123"); u_func.is_active = True; u_func.save()
cfunc = Client()
cfunc.post("/login/", {"username": "funcionario@test.cl", "password": "Clave.123"}, follow=True)
assert cfunc.get("/vecinos/").status_code == 200, "funcionario ve vecinos"
assert cfunc.get("/atenciones/").status_code == 200, "funcionario ve atenciones"
assert cfunc.get("/atenciones/crear/").status_code == 200, "funcionario crea atencion"
assert cfunc.get("/usuarios/").status_code == 403, "funcionario no ve usuarios"
assert cfunc.get("/delegaciones/").status_code == 403, "funcionario no ve delegaciones"

# Codigo visible: los listados muestran la referencia, no la clave interna.
# Las atenciones no entran aca porque la carga de datos no crea ninguna: su
# codigo lo cubre la prueba de apps/atenciones/tests.py.
for ruta, prefijo in [("/vecinos/", "VEC-"), ("/delegaciones/", "DEL-"),
                      ("/cargos/", "CRG-"), ("/roles/", "ROL-"), ("/metas/", "MET-")]:
    assert prefijo in c.get(ruta).content.decode(), f"{ruta} debe mostrar {prefijo}"

# Ciclo de las acciones: desactivar (siempre), eliminar (si nadie la usa), reactivar
from apps.organizacion.models import Delegacion
from apps.catalogos.models import Meta
del_test = Delegacion.objects.create(nombre="Delegacion Test")
meta_test = Meta.objects.create(nombre="Meta Test", delegacion=del_test)

# Eliminar una delegacion en uso se bloquea: la fila sobrevive
c.post(f"/delegaciones/{del_test.pk}/eliminar/", follow=True)
del_test.refresh_from_db()
assert Delegacion.todos.filter(pk=del_test.pk).exists(), "no debia borrarse"

# Desactivar esa misma delegacion SIEMPRE es posible: solo se marca
c.post(f"/delegaciones/{del_test.pk}/desactivar/", follow=True)
del_test.refresh_from_db()
assert del_test.eliminado is not None, "debía quedar desactivada"
assert del_test.estado == "inactivo"
assert Delegacion.todos.filter(pk=del_test.pk).exists(), "desactivar no borra"

# Reactivar la devuelve a circulacion
c.post(f"/delegaciones/{del_test.pk}/reactivar/", follow=True)
del_test.refresh_from_db()
assert del_test.eliminado is None and del_test.estado == "activo"

# La delegacion sigue en uso, asi que se desactiva la meta y despues se borra
referencia_meta = meta_test.referencia
c.post(f"/metas/{meta_test.pk}/desactivar/", follow=True)
meta_test.refresh_from_db()
assert meta_test.eliminado is not None, "meta desactivada"
r_list = c.get("/metas/")
assert referencia_meta in r_list.content.decode(), "la meta desactivada debe verse con su codigo"

c.post(f"/metas/{meta_test.pk}/reactivar/", follow=True)
meta_test.refresh_from_db()
assert meta_test.eliminado is None and meta_test.estado == "activo"

c.post(f"/metas/{meta_test.pk}/eliminar/", follow=True)
assert not Meta.todos.filter(pk=meta_test.pk).exists(), "la meta sin uso debia borrarse"

# El codigo se deriva del nombre: el alta no lo pide
assert del_test.codigo == "delegacion-test", del_test.codigo
assert referencia_meta.startswith("MET-"), referencia_meta

# Registro público: el correo es el identificador y no se puede repetir. El
# nombre y el apellido son obligatorios, y el correo se guarda en minúsculas.
alta = {"email": "Nuevo@Test.CL", "first_name": "Nuevo", "last_name": "Apellido",
        "password": "Clave.123"}
assert a.post("/api/v1/auth/register/", alta).status_code == 201, "registro"
nuevo = U.objects.get(email="nuevo@test.cl")
assert (nuevo.first_name, nuevo.last_name) == ("Nuevo", "Apellido"), "titular guardado"
assert a.post("/api/v1/auth/register/", alta).status_code == 400, "correo repetido"
assert a.post("/api/v1/auth/register/",
              {"email": "sin-titular@test.cl", "password": "Clave.123"}).status_code == 400, "sin titular"

# Recuperación de contraseña: bloquea la cuenta y la reactiva al guardarla.
a.post("/api/v1/auth/recover/", {"email": "admin@test.cl"})
u.refresh_from_db()
assert u.is_active is False, "la cuenta debía bloquearse al pedir recuperación"
assert a.post("/api/v1/auth/login/",
              {"email": "admin@test.cl", "password": "Clave.123"}).status_code == 401, "bloqueada"
rec = RecuperacionPassword.objects.filter(usuario=u).order_by("-creado").first()
assert rec is not None, "sin recuperación"
assert a.post("/api/v1/auth/verify/",
              {"email": "admin@test.cl", "code": rec.codigo}).status_code == 200, "verify"
assert a.post("/api/v1/auth/new-password/",
              {"email": "admin@test.cl", "code": rec.codigo,
               "password": "Nueva.Clave.123"}).status_code == 200, "nueva password"
u.refresh_from_db()
assert u.is_active is True, "la cuenta debía reactivarse"
assert a.post("/api/v1/auth/login/",
              {"email": "admin@test.cl", "password": "Nueva.Clave.123"}).status_code == 200, "login nuevo"
print("SMOKE OK")
PY

printf '\nVERIFICACIÓN OK\n'
