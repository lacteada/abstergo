"""Healthcheck mínimo para monitoreo y disponibilidad (RNF-001/RNF-018)."""

from django.db import connection
from django.http import JsonResponse


def salud(request):
    """Responde 200 si la aplicación y la base están operativas."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:
        return JsonResponse({"estado": "error", "base": "error"}, status=503)
    return JsonResponse({"estado": "ok", "base": "ok"})
