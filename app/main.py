"""Aplicación didáctica: portal sencillo de pedidos, sin dependencias externas."""

import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer


APP_VERSION = "2.0"
LIMITE_PREDETERMINADO = 20


def estado_por_tiempo(milisegundos):
    """Decide si el tiempo de respuesta es aceptable para este ejemplo."""
    if milisegundos < 0:
        raise ValueError("El tiempo no puede ser negativo")

    return "saludable" if milisegundos <= 500 else "revisar"


def obtener_estado_aplicacion():
    """Determina el estado de la aplicación según MAINTENANCE_MODE."""
    mantenimiento = os.environ.get(
        "MAINTENANCE_MODE", "false"
    ).strip().lower() == "true"

    if mantenimiento:
        return 503, "mantenimiento"

    return 200, "activo"


def obtener_limite_pedidos():
    """Obtiene el límite de pedidos desde la configuración externa."""
    valor = os.environ.get("LIMITE_PEDIDOS")

    if valor is None:
        return LIMITE_PREDETERMINADO

    limite = int(valor)

    if limite < 1:
        raise ValueError("El límite de pedidos debe ser mayor que cero")

    return limite


class Manejador(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path not in ("/", "/salud", "/pedidos/limite"):
            self.send_error(404, "Ruta no encontrada")
            return

        codigo_http, estado = obtener_estado_aplicacion()

        if self.path == "/pedidos/limite":
            respuesta = {
                "aplicacion": "portal-pedidos",
                "version": APP_VERSION,
                "entorno": os.environ.get("APP_ENV", "local"),
                "limite": obtener_limite_pedidos()
            }
        else:
            respuesta = {
                "aplicacion": "portal-pedidos",
                "estado": estado,
                "version": APP_VERSION,
                "entorno": os.environ.get("APP_ENV", "local")
            }

        datos = json.dumps(respuesta).encode("utf-8")

        self.send_response(codigo_http)
        self.send_header(
            "Content-Type",
            "application/json; charset=utf-8"
        )
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", "8080"))

    print(
        f"Portal de ejemplo disponible en http://localhost:{puerto}"
    )

    HTTPServer(("0.0.0.0", puerto), Manejador).serve_forever()