#!/usr/bin/env python3
"""Control operativo del portal: 20 solicitudes por cada endpoint."""

import argparse
import json
import math
import time
from urllib.error import HTTPError, URLError
from urllib.request import urlopen


def solicitar(url: str, timeout: float):
    inicio = time.perf_counter()
    try:
        with urlopen(url, timeout=timeout) as respuesta:
            cuerpo = respuesta.read().decode("utf-8")
            codigo = respuesta.status
        datos = json.loads(cuerpo)
        return codigo, datos, None
    except HTTPError as exc:
        cuerpo = exc.read().decode("utf-8", errors="replace")
        try:
            datos = json.loads(cuerpo)
        except (ValueError, TypeError):
            datos = None
        return exc.code, datos, f"HTTP {exc.code}"
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        return None, None, str(exc)
    finally:
        duracion_ms = (time.perf_counter() - inicio) * 1000
        solicitar.ultima_latencia_ms = duracion_ms


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True, help="URL base, por ejemplo http://127.0.0.1:8080")
    parser.add_argument("--expected-limit", type=int, required=True)
    parser.add_argument("--requests-per-route", type=int, default=20)
    parser.add_argument("--timeout", type=float, default=3.0)
    parser.add_argument("--output", help="Ruta opcional para guardar el informe JSON")
    args = parser.parse_args()

    if args.expected_limit < 1 or args.requests_per_route < 20:
        parser.error("expected-limit debe ser positivo y requests-per-route debe ser al menos 20")

    base = args.url.rstrip("/")
    checks = {
        "/salud": lambda d: isinstance(d, dict) and d.get("estado") == "activo" and d.get("entorno") == "test",
        "/pedidos/limite": lambda d: isinstance(d, dict) and d.get("limite") == args.expected_limit and d.get("entorno") == "test",
    }
    mediciones = {ruta: [] for ruta in checks}
    errores = {ruta: 0 for ruta in checks}
    detalles = []

    for ruta, validar in checks.items():
        for numero in range(1, args.requests_per_route + 1):
            codigo, datos, error = solicitar(base + ruta, args.timeout)
            latencia = solicitar.ultima_latencia_ms
            mediciones[ruta].append(latencia)
            if error is None and codigo != 200:
                error = f"HTTP esperado 200, recibido {codigo}"
            if error is None and not validar(datos):
                esperado = "estado activo y entorno test" if ruta == "/salud" else f"límite {args.expected_limit} y entorno test"
                error = f"Resultado funcional inesperado; se esperaba {esperado}; recibido {datos}"
            if error:
                errores[ruta] += 1
                detalles.append({"ruta": ruta, "solicitud": numero, "error": error})

    total = sum(len(v) for v in mediciones.values())
    total_errores = sum(errores.values())
    todas_latencias = sorted(lat for valores in mediciones.values() for lat in valores)
    p90 = todas_latencias[math.ceil(0.90 * len(todas_latencias)) - 1]
    tasa = total_errores / total * 100
    aceptada = tasa <= 1.0 and p90 <= 500.0

    informe = {
        "url": base,
        "limite_esperado": args.expected_limit,
        "solicitudes_por_ruta": args.requests_per_route,
        "solicitudes_totales": total,
        "resultados_por_ruta": {
            ruta: {
                "solicitudes": len(mediciones[ruta]),
                "errores": errores[ruta],
                "tasa_errores_pct": round(errores[ruta] / len(mediciones[ruta]) * 100, 2),
                "latencia_p90_ms": round(sorted(mediciones[ruta])[math.ceil(0.90 * len(mediciones[ruta])) - 1], 2),
            } for ruta in checks
        },
        "errores_totales": total_errores,
        "tasa_errores_pct": round(tasa, 2),
        "latencia_p90_ms": round(p90, 2),
        "umbrales": {"tasa_errores_pct_max": 1.0, "latencia_p90_ms_max": 500.0},
        "decision": "ACEPTADA" if aceptada else "RECHAZADA",
        "detalles_errores": detalles,
    }
    salida = json.dumps(informe, ensure_ascii=False, indent=2)
    print(salida)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as archivo:
            archivo.write(salida + "\n")
    return 0 if aceptada else 1


if __name__ == "__main__":
    raise SystemExit(main())
