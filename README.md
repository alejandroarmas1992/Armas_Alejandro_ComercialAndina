# Semana 1 — Infraestructura reproducible con Bicep

Ejemplo didáctico original de apoyo a los **tres materiales propios** y la **Tarea 1** de la asignatura *Automatización y Entrega Continua en la Nube*. Mantiene el código en GitHub gratuito y utiliza **exclusivamente el entorno autorizado del laboratorio AZ-400** para operaciones de Azure.

## Estructura

- `main.bicep`: parámetros, validación de entornos, nombre estable, etiquetas y módulo reutilizable.
- `modules/storage.bicep`: cuenta StorageV2 de ejemplo con HTTPS y TLS mínimo.
- `params/dev.bicepparam` y `params/test.bicepparam`: dos configuraciones de entorno.

## Prerrequisitos

1. Git y cuenta gratuita GitHub para versionar el código.
2. VS Code con extensión Bicep y Azure CLI con Bicep habilitado (o las herramientas disponibles en el laboratorio).
3. Acceso **asignado por la UDLA** al laboratorio AZ-400 «Deployments using Azure Bicep templates». Los estudiantes no necesitan una suscripción personal.

## Comprobación local (sin crear recursos)

```bash
az bicep version
az bicep build --file main.bicep
az bicep lint --file main.bicep
az bicep build-params --file params/dev.bicepparam
```

> `build` y `lint` son comprobaciones locales. No prueban permisos ni existencia del grupo de recursos.

## Comprobación y ejecución en laboratorio autorizado

Reemplazar **`<RG_LAB>`** por el grupo de recursos asignado. Ejecutar solo cuando el laboratorio esté disponible y según sus instrucciones.

```bash
az account show --output table
az deployment group validate --resource-group <RG_LAB> --parameters params/dev.bicepparam
az deployment group what-if --resource-group <RG_LAB> --parameters params/dev.bicepparam
az deployment group create --resource-group <RG_LAB> --parameters params/dev.bicepparam
```

Para pruebas repetir con `params/test.bicepparam`, únicamente si el entorno de laboratorio lo permite. Guardar evidencias de compilación, linter, `what-if`, despliegue y nombre final del recurso. Repetir `what-if` para observar si existen cambios previstos.

**Precauciones:** `what-if` presenta una predicción y puede generar falsos positivos; no sustituye la validación final. El despliegue consume recursos del laboratorio. Eliminar recursos **solo** siguiendo la política/instrucciones del laboratorio, nunca borrar el grupo de recursos completo sin autorización.

## Referencias

- Qué es Bicep: https://learn.microsoft.com/es-es/azure/azure-resource-manager/bicep/overview
- Módulos: https://learn.microsoft.com/es-es/azure/azure-resource-manager/bicep/modules
- Parámetros: https://learn.microsoft.com/es-es/azure/azure-resource-manager/bicep/parameter-files
- CLI: https://learn.microsoft.com/es-es/azure/azure-resource-manager/bicep/bicep-cli
- What-if: https://learn.microsoft.com/es-es/azure/azure-resource-manager/bicep/deploy-what-if

---

# Actividad: análisis de seguridad y control operativo

## Control operativo

El script `scripts/medir_portal.py` realiza **20 solicitudes a `/salud` y 20 a `/pedidos/limite` por escenario**. Considera error cualquier código HTTP distinto de 200 o una respuesta funcional diferente de la esperada. Calcula la tasa de errores y la latencia p90, e informa los valores medidos incluso cuando se incumplen los umbrales.

Criterios de aceptación:

- `/salud`: HTTP 200, estado `activo` y entorno `test`.
- `/pedidos/limite`: HTTP 200 y límite funcional esperado de 5.
- Tasa de errores: máximo 1 %.
- Latencia p90: máximo 500 ms.

El workflow `.github/workflows/control-operativo.yml` descarga la imagen publicada en la Tarea 3 desde GitHub Container Registry y la fija por digest (`sha256:257108452873b6345d10f57d6129fe4aed9d9b43211144701dc12457673c54b3`). Reutiliza exactamente esa misma imagen en los tres escenarios. Cada contenedor recibe su configuración mediante `LIMITE_PEDIDOS`; por ello, la recuperación no requiere reconstruir la imagen. La ejecución del workflow termina deliberadamente en estado **failed** después de comprobar que el escenario problemático fue rechazado y que el escenario recuperado fue aceptado. Así queda evidencia automatizada del control que detecta la desviación.

### Resultados de los escenarios

Los siguientes resultados corresponden a las mediciones locales realizadas con la misma imagen Docker fijada por digest. Se ejecutaron 20 solicitudes por ruta en cada escenario (40 por escenario).

| Escenario | Límite configurado | Solicitudes | Errores | Errores (%) | Latencia p90 (ms) | Decisión |
|---|---:|---:|---:|---:|---:|---|
| Inicial | 5 | 40 | 0 | 0 % | 15.99 | ACEPTADA |
| Problemático | 20 | 40 | 20 | 50 % | 15.14 | RECHAZADA |
| Recuperado | 5 | 40 | 0 | 0 % | 24.73 | ACEPTADA |

El escenario problemático fue rechazado porque las 20 respuestas de `/pedidos/limite` devolvieron un límite de 20 en lugar del valor esperado de 5. La recuperación se realizó modificando la configuración del contenedor a 5, sin reconstruir la imagen.

Los informes JSON de las pruebas locales se encuentran en `evidencias/`. La ejecución automatizada y sus artefactos se pueden consultar en [GitHub Actions](https://github.com/alejandroarmas1992/Armas_Alejandro_ComercialAndina/actions/workflows/control-operativo.yml). Una vez ejecutada la acción, se debe añadir el enlace específico de esa ejecución.

## Análisis de vulnerabilidades con Trivy

Se ejecutó Trivy 0.77.0 sobre la imagen publicada en la Tarea 3, utilizando el digest indicado en este documento. El escaneo de vulnerabilidades identificó los siguientes resultados:

| Severidad | Hallazgos |
|---|---:|
| CRITICAL | 0 |
| HIGH | 51 |
| MEDIUM | 77 |
| LOW | 69 |
| UNKNOWN | 20 |
| **Total** | **217** |

La imagen analizada utiliza Debian 13.8 y contiene 87 paquetes del sistema operativo. El escaneo de paquetes Python no reportó vulnerabilidades.

**Acción recomendada:** revisar y actualizar la imagen base Debian y los paquetes del sistema operativo que presentan vulnerabilidades, especialmente los componentes señalados por Trivy. Verificar la disponibilidad de versiones corregidas, reconstruir una nueva imagen y repetir el escaneo antes de publicarla. Durante esta actividad se conserva el digest original para garantizar que los tres escenarios operativos utilicen exactamente la misma imagen.

El informe completo del escaneo se conserva en `evidencias/trivy-report.json`.

## Ejecución local del control operativo

Con la imagen construida y el contenedor activo en el puerto 8080:

```bash
python3 scripts/medir_portal.py \
  --url http://127.0.0.1:8080 \
  --expected-limit 5 \
  --requests-per-route 20 \
  --output resultado.json
```

El código de salida es `0` cuando se cumplen los umbrales y `1` cuando el control rechaza el escenario.
