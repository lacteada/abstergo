PY ?= venv/bin/python
DJANGO_SETTINGS_MODULE ?= config.settings_test
export DJANGO_SETTINGS_MODULE

.PHONY: help setup run migrate seed test lint check verify preflight

help:
	@printf '%s\n' \
	  'make setup    Crear venv e instalar dependencias' \
	  'make run      Levantar el servidor local' \
	  'make migrate  Aplicar migraciones' \
	  'make seed     Cargar datos de demostración' \
	  'make test     Correr pytest' \
	  'make lint     Ruff check + format check' \
	  'make check    Django check + migraciones pendientes' \
	  'make verify   Puerta completa (scripts/verificar.sh)' \
	  'make preflight  Comprobar usuarios, datos y pantallas de la demo'

setup:
	python3 -m venv venv
	$(PY) -m pip install -r requirements.txt -r requirements-dev.txt

run:
	$(PY) manage.py runserver

migrate:
	$(PY) manage.py migrate

seed:
	$(PY) manage.py cargar_datos

test:
	$(PY) -m pytest -q

lint:
	$(PY) -m ruff check .
	$(PY) -m ruff format --check .

check:
	$(PY) manage.py check
	$(PY) manage.py makemigrations --check --dry-run

verify:
	bash scripts/verificar.sh

preflight:
	$(PY) scripts/preflight_demo.py
