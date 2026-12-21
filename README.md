# Comercial Andina – Automatización DevOps y DevSecOps

**Proyecto académico:** Diplomado DevOps
**Repositorio:** [Armas_Alejandro_ComercialAndina](https://github.com/alejandroarmas1992/Armas_Alejandro_ComercialAndina)
**Plataforma:** GitHub, GitHub Actions, Azure Bicep, Docker, GitHub Container Registry (GHCR) y Trivy.

## 1. Descripción general

Este repositorio reúne cuatro actividades prácticas orientadas a implementar procesos de infraestructura como código, integración continua, control de calidad, publicación de contenedores, recuperación de versiones y validación operativa y de seguridad.

El desarrollo se organiza en cuatro tareas:

1. **Infraestructura reproducible:** implementación de almacenamiento en Azure mediante Bicep y configuración de Soft Delete.
2. **Calidad de aplicación y CI/CD:** incorporación del modo mantenimiento y validaciones automatizadas para controlar la entrega.
3. **Contenedores y recuperación:** publicación de versiones de la aplicación en GHCR, ejecución de imágenes y recuperación de versiones anteriores.
4. **Control operativo y seguridad:** análisis de vulnerabilidades con Trivy y pruebas automatizadas de comportamiento, rendimiento y configuración.

El objetivo es demostrar que los cambios pueden ser controlados, probados, reproducidos y recuperados mediante procesos automatizados y trazables.

---

## 2. Estructura del repositorio

```text
.
├── .github/
│   └── workflows/
│       ├── ci.yml
│       ├── deploy-app.yml
│       └── control-operativo.yml
├── app/
│   ├── __init__.py
│   └── main.py
├── evidencias/
│   ├── escenario-inicial.json
│   ├── escenario-problematico.json
│   ├── escenario-recuperado.json
│   └── trivy-report.json
├── modules/
│   └── storage.bicep
├── params/
│   ├── dev.bicepparam
│   ├── test.bicepparam
│   ├── dev.json
│   ├── test.json
│   ├── dev.snapshot.json
│   └── test.snapshot.json
├── scripts/
│   └── medir_portal.py
├── tests/
│   └── test_main.py
├── Dockerfile
├── main.bicep
└── README.md
```

---

# 3. Tarea 1 – Infraestructura reproducible con Azure Bicep

## Objetivo

Implementar infraestructura como código (IaC) para administrar un mecanismo de recuperación de archivos eliminados en Azure Blob Storage, utilizando Bicep y parámetros independientes para los ambientes de desarrollo y pruebas.

## Implementación

Se desarrolló una plantilla reutilizable que contempla:

- Cuenta de almacenamiento y contenedor privado de Blob Storage.
- Soft Delete para permitir la recuperación de blobs eliminados.
- Retención parametrizada por ambiente.
- Separación de configuraciones de desarrollo (`dev`) y pruebas (`test`).
- Snapshots para comprobar los cambios realizados.
- Validación de los cambios mediante compilación, lint y comparación de configuraciones.

## Configuración inicial y final

| Ambiente | Retención inicial | Retención final |
|---|---:|---:|
| Desarrollo (`dev`) | 7 días | 7 días |
| Pruebas (`test`) | 14 días | 30 días |

El requerimiento de cambio solicitó ampliar la retención del ambiente de pruebas a 30 días, manteniendo intacta la configuración de desarrollo.

Se actualizaron los parámetros correspondientes y se generaron los Snapshots para comprobar que el cambio afectara únicamente al ambiente solicitado.

## Resultado

- Plantilla Bicep implementada.
- Parámetros independientes para cada ambiente.
- Snapshots iniciales y finales disponibles en el repositorio.
- Configuración de desarrollo conservada en 7 días.
- Configuración de pruebas actualizada a 30 días.
- Cambios registrados en Git.

**Ejecución de validación:** [GitHub Actions – Tarea 1](https://github.com/alejandroarmas1992/Armas_Alejandro_ComercialAndina/actions/runs/50675819765)

**Evidencia en video:** [Ver grabación de la Tarea 1](https://teams.microsoft.com/l/meetingrecap?driveId=b%21Urjq-WSPvU2LbFulioedMiTPxfqF0_VFmijHJhG0mkfRvBgidKSdTqodqvr5l8WE&driveItemId=01KPLUJUZG6H54AATAHFHIIO7D4U7LAUGO&sitePath=https%3A%2F%2Fudlaec-my.sharepoint.com%2F%3Av%3A%2Fg%2Fpersonal%2Fjonathan_armas_collahuazo_udla_edu_ec%2FIQAm8fvAAmA5ToQ74-U-sFDOAVVDg0mTDV05Hp55nvkJ0Mg&fileUrl=https%3A%2F%2Fudlaec-my.sharepoint.com%2Fpersonal%2Fjonathan_armas_collahuazo_udla_edu_ec%2FDocuments%2FRecordings%2FReuni%C3%B3n+con+%28Estudiante%29+Jonathan+Alejandro+Armas+Collahuazo-20261216_002137-Grabaci%C3%B3n+de+la+reuni%C3%B3n.mp4%3Fweb%3D1&threadId=19%3Ameeting_YmFmZjZkODUtZDE0ZS00ODQyLWFhYjctYjZhYWQ4MDhjNjBj%40thread.v2&organizerId=de46d0f4-6f8f-43bd-b806-5961e54bf041&tenantId=585a4d92-db1d-4bbb-b5ac-c5299e3894e3&callId=d3451fa9-9ff4-48de-917f-9c5530bb8d07&threadType=Meeting&meetingType=MeetNow&subType=RecapSharingLink_RecapCore&recapType=RecordingAndTranscript)

---

# 4. Tarea 2 – Calidad de aplicación y CI/CD

## Objetivo

Incorporar un mecanismo de mantenimiento controlado mediante variables de entorno y establecer una validación automatizada que impida entregar una aplicación cuando no se encuentre operativa.

## Implementación

Se incorporó la variable de entorno:

```text
MAINTENANCE_MODE
```

El comportamiento del endpoint `/salud` depende de esta configuración:

| Configuración | Código HTTP | Estado |
|---|---:|---|
| `MAINTENANCE_MODE=false` | 200 | `activo` |
| `MAINTENANCE_MODE=true` | 503 | `mantenimiento` |

Se implementaron pruebas unitarias para comprobar ambos comportamientos, conservando las pruebas existentes.

## Pipeline de integración y entrega

El flujo automatizado contempla:

1. Ejecutar las pruebas unitarias.
2. Generar el artefacto de la aplicación.
3. Recuperar el mismo artefacto en un trabajo posterior.
4. Ejecutar la aplicación sin volver a empaquetarla.
5. Consultar `/salud`.
6. Validar que la respuesta sea HTTP 200 y que el estado sea `activo`.

## Resultados de las ejecuciones

| Escenario | Resultado de pruebas unitarias | Validación de entrega | Resultado |
|---|---|---|---|
| Mantenimiento activado | Correctas | Rechazada (HTTP 503) | Fallo esperado |
| Mantenimiento desactivado | Correctas | Aprobada (HTTP 200) | Correcto |

**Ejecución con mantenimiento activado:** [GitHub Actions – Validación negativa](https://github.com/alejandroarmas1992/Armas_Alejandro_ComercialAndina/actions/runs/50680923215)

**Ejecución con mantenimiento desactivado:** [GitHub Actions – Entrega autorizada](https://github.com/alejandroarmas1992/Armas_Alejandro_ComercialAndina/actions/runs/50681328222)

## Conclusión

Las pruebas unitarias pueden aprobar porque verifican que el comportamiento de mantenimiento funciona correctamente. Sin embargo, la validación de entrega es una comprobación adicional: si la aplicación está en mantenimiento, no debe publicarse como una versión operativa.

Finalmente, se dejó desactivado el modo mantenimiento para permitir la entrega normal de la aplicación.

---

# 5. Tarea 3 – Contenedores, publicación y recuperación de versiones

## Objetivo

Empaquetar la aplicación en imágenes Docker, publicar las versiones en GitHub Container Registry y demostrar que es posible recuperar una versión anterior sin reconstruir la imagen.

## Implementación

Se incorporó el endpoint:

```text
/pedidos/limite
```

Este endpoint devuelve el límite de pedidos configurado mediante la variable de entorno `LIMITE_PEDIDOS`.

Se implementaron dos versiones:

| Versión | Límite predeterminado |
|---|---:|
| 1.0 | 10 pedidos |
| 2.0 | 20 pedidos |

La variable `LIMITE_PEDIDOS` permite sobrescribir el valor predeterminado sin modificar el código de la aplicación.

## Publicación de imágenes

Las imágenes se publicaron en GitHub Container Registry:

```text
ghcr.io/alejandroarmas1992/armas_alejandro_comercialandina
```

### Identificación por digest

**Versión 1.0**

```text
sha256:ac07a6e78b0a8a638c07cc95a5ab30552cffdcf0ae703addc6c98031a81b7821
```

**Versión 2.0**

```text
sha256:257108452873b6345d10f57d6129fe4aed9d9b43211144701dc12457673c54b3
```

Los digests permiten identificar de forma inmutable las imágenes publicadas y garantizar que se ejecute exactamente el artefacto seleccionado.

### Ejecuciones de publicación

- [Publicación de versión 1.0 – GitHub Actions](https://github.com/alejandroarmas1992/Armas_Alejandro_ComercialAndina/actions/runs/50685479202)
- [Publicación de versión 2.0 – GitHub Actions](https://github.com/alejandroarmas1992/Armas_Alejandro_ComercialAndina/actions/runs/50688578903)

## Escenario inicial y recuperación

Se verificaron los siguientes escenarios:

| Ambiente | Escenario inicial | Escenario recuperado |
|---|---|---|
| Desarrollo (`dev`) | Versión 2.0, límite 5 | Versión 2.0, límite 5 |
| Pruebas (`test`) | Versión 2.0, límite 20 | Versión 1.0, límite 10 |

La recuperación consistió en cambiar únicamente el contenedor del ambiente de pruebas para utilizar la imagen 1.0 previamente publicada.

No fue necesario reconstruir la imagen ni modificar el ambiente de desarrollo.

## Resultado

- Dos versiones publicadas en GHCR.
- Imágenes identificadas por digest.
- Ejecución simultánea de contenedores en puertos independientes.
- Configuración de límites mediante variables de entorno.
- Recuperación de la versión anterior mediante reutilización de la imagen publicada.
- Validación de respuestas HTTP.

---

# 6. Tarea 4 – Control operativo y seguridad

## Objetivo

Incorporar análisis de vulnerabilidades y controles operativos automatizados para comprobar que la aplicación funciona correctamente, detectar configuraciones problemáticas y verificar su recuperación.

## Análisis de seguridad con Trivy

Se utilizó Trivy para analizar la imagen publicada en GHCR correspondiente a la versión 2.0.

**Imagen analizada:**

```text
ghcr.io/alejandroarmas1992/armas_alejandro_comercialandina@sha256:257108452873b6345d10f57d6129fe4aed9d9b43211144701dc12457673c54b3
```

### Resumen del análisis

| Severidad | Vulnerabilidades encontradas |
|---|---:|
| CRITICAL | 0 |
| HIGH | 51 |
| MEDIUM | 77 |
| LOW | 69 |
| UNKNOWN | 20 |
| **TOTAL** | **217** |

El análisis identificó vulnerabilidades en paquetes del sistema operativo Debian. El escaneo de dependencias Python no reportó vulnerabilidades.

### Recomendación de seguridad

Actualizar la imagen base Debian y los paquetes del sistema operativo que presentan vulnerabilidades, verificando las versiones corregidas disponibles.

Posteriormente, construir una nueva imagen, ejecutar nuevamente el escaneo Trivy y comparar los resultados.

El digest original se conserva para garantizar la reproducibilidad de los escenarios operativos evaluados.

El reporte completo se encuentra en:

```text
evidencias/trivy-report.json
```

## Validación operativa

Se implementó el script:

```text
scripts/medir_portal.py
```

El script realiza solicitudes HTTP a los endpoints:

- `/salud`
- `/pedidos/limite`

Los criterios de aceptación son:

| Indicador | Criterio |
|---|---:|
| Estado de `/salud` | HTTP 200 |
| Límite esperado | 5 pedidos |
| Tasa de errores | Máximo 1 % |
| Latencia p90 | Máximo 500 ms |
| Solicitudes mínimas | 20 por endpoint y escenario |

## Escenarios de control operativo

Los tres escenarios se ejecutaron utilizando la misma imagen Docker, identificada por digest.

| Escenario | Límite configurado | Solicitudes | Errores | Tasa de errores | p90 | Resultado |
|---|---:|---:|---:|---:|---:|---|
| Inicial | 5 | 40 | 0 | 0 % | 0,59 ms | ACEPTADO |
| Problemático | 20 | 40 | 20 | 50 % | 0,59 ms | RECHAZADO |
| Recuperado | 5 | 40 | 0 | 0 % | 0,59 ms | ACEPTADO |

Cada escenario contempla 20 solicitudes al endpoint `/salud` y 20 al endpoint `/pedidos/limite`.

### Interpretación de resultados

- **Inicial:** la aplicación responde correctamente y cumple el límite operativo esperado de 5 pedidos.
- **Problemático:** el límite cambia a 20, lo que provoca el rechazo de la validación operativa.
- **Recuperado:** se restablece el límite a 5 sin reconstruir la imagen y la validación vuelve a ser aceptada.

## Automatización y detección del problema

Se creó el workflow:

```text
.github/workflows/control-operativo.yml
```

El workflow automatiza:

1. Análisis de vulnerabilidades con Trivy.
2. Ejecución de los tres escenarios operativos.
3. Medición de errores y latencia.
4. Validación de los resultados esperados.
5. Almacenamiento de evidencias JSON y reporte de seguridad.

**Ejecución del workflow:** [GitHub Actions – Control operativo y seguridad](https://github.com/alejandroarmas1992/Armas_Alejandro_ComercialAndina/actions/runs/50721107389)

**Importante:** la ejecución termina deliberadamente en estado fallido cuando confirma que detectó y rechazó el escenario problemático. Esto demuestra que el control operativo identifica una configuración incorrecta y evita considerarla válida. Los escenarios inicial y recuperado son aceptados.

Las evidencias se encuentran en:

```text
evidencias/
├── escenario-inicial.json
├── escenario-problematico.json
├── escenario-recuperado.json
└── trivy-report.json
```

---

# 7. Historial de cambios en Git

El desarrollo de las actividades se realizó mediante ramas independientes y posterior integración en `main`.

| Tarea | Commit representativo | Descripción |
|---|---|---|
| Tarea 1 | `ef9f676` | Actualización de retención de pruebas a 30 días |
| Tarea 2 | `ed92ee9` | Desactivación de mantenimiento y autorización de entrega |
| Tarea 3 | `5b321a6` | Integración de versión 1.0 para publicación GHCR |
| Tarea 3 | `fe09bdb` | Publicación de versión 2.0 con límite de 20 pedidos |
| Tarea 4 | `44c148c` | Implementación de control operativo y escaneo de seguridad |

La rama `main` contiene la integración de las cuatro tareas.

---

# 8. Tecnologías utilizadas

| Tecnología | Aplicación en el proyecto |
|---|---|
| Git y GitHub | Control de versiones y colaboración |
| GitHub Actions | Automatización de CI/CD |
| Azure Bicep | Infraestructura como código |
| Azure Blob Storage | Almacenamiento y recuperación de archivos |
| Python | Desarrollo de la aplicación y pruebas |
| Unittest | Pruebas unitarias |
| Docker | Empaquetado y ejecución de contenedores |
| GHCR | Registro de imágenes Docker |
| Trivy | Análisis de vulnerabilidades |
| JSON | Almacenamiento de evidencias operativas |

---

# 9. Conclusiones generales

El proyecto permitió implementar un flujo de trabajo DevOps que cubre distintas etapas del ciclo de vida de una aplicación:

- La infraestructura se define mediante código y parámetros reproducibles.
- Las pruebas automatizadas permiten detectar condiciones que impiden una entrega segura.
- Las imágenes Docker se publican y se identifican mediante digests.
- La recuperación de versiones permite regresar a una versión anterior sin reconstruir la imagen.
- Los controles operativos permiten detectar configuraciones incorrectas y verificar su recuperación.
- El análisis de seguridad permite identificar vulnerabilidades y establecer acciones correctivas.

Las cuatro actividades demuestran la importancia de automatizar, validar y mantener trazabilidad durante todo el proceso de desarrollo y entrega de software.

---

**Repositorio del proyecto:** [GitHub – Comercial Andina](https://github.com/alejandroarmas1992/Armas_Alejandro_ComercialAndina)