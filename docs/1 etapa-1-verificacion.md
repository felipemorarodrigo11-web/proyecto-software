# Verificación técnica y demostración de etapa 1

Cierre técnico preparado el 15 de octubre de 2026. Implementación base: b4fc7ec.
La aplicación cumple los requisitos funcionales comprobados para el alcance
académico de una API web con interfaz Swagger.

## Consigna y evidencia

- **Carga PDF y validación**: POST `/documents/upload`; extensión, firma,
  estructura y tamaño comprobados en `tests/test_requirements.py`. Corrupción
  y cifrado: 400; exceso de tamaño: 413; campo ausente: 422.
- **Sólo texto**: pypdf extrae texto multipágina separado por saltos de línea.
  Se comprueba con PDF reales generados por `tests/pdf_factory.py`.
- **NoSQL y checksum**: TinyDB guarda texto y metadatos con SHA-256 de los bytes
  originales. La demostración verifica checksum exacto y lectura tras reiniciar.
- **CRUD**: alta 201, lista/detalle y reemplazo 200, eliminación 204, ausente 404.
  El reemplazo mantiene ID y fecha de creación y agrega fecha de actualización.
- **Sin persistencia temporal del PDF**: recepción multipart en BytesIO;
  pruebas de POST/PUT de más de 2 MiB y rechazos controlan que no se creen
  temporales. El JSON de TinyDB y su bloqueo almacenan datos y coordinación,
  nunca el archivo PDF binario.
- **Sin duplicados**: checksum único en alta/reemplazo bajo el mismo bloqueo
  entre procesos; repetidos con otro nombre devuelven 409. Se comprueban
  solicitudes y procesos concurrentes y conservación del original al fallar PUT.
- **Tecnología y gestión**: Python, FastAPI, `uv.lock`, configuración externa,
  CI Windows/Linux y [GitHub Projects](https://github.com/users/TomiCaratti13/projects/2).

## Resultados reproducibles

```bash
uv sync --locked
uv run --frozen python -m pytest -q
uv run --frozen python -m tests.demo
uv run --frozen python -m tests.benchmark --requests 100 --concurrency 4 --pages 3
```

La verificación local de esta entrega aprobó **42 pruebas** y **13 pasos HTTP**
de `tests.demo`. La demostración inicia Uvicorn en localhost con un puerto libre,
una base aislada y PDF generados en memoria; reinicia el proceso para comprobar
persistencia y elimina sus propios registros. No usa `DB_PATH` de la app habitual.

Medición local del 14 de octubre: 100 cargas, concurrencia 4, PDF de 3 páginas,
100 persistidos; 113,56 solicitudes/s, p50 32,31 ms y p95 35,15 ms. Transporte
ASGI sin red, TinyDB en disco; estas cifras no garantizan capacidad de producción.
La CI de cada commit se consulta en [Actions](https://github.com/felipemorarodrigo11-web/proyecto-software/actions).

## Demostración desde Swagger

Preparar muestras del cliente en una carpeta nueva:

```bash
uv run --frozen python -m tests.demo --samples .demo-etapa1
uv run --frozen python -m uvicorn app.main:app --reload
```

Abrir http://localhost:8000/docs. En cada bloque usar **Try it out** y **Execute**:

1. POST con `original.pdf`: 201; mostrar las dos páginas de texto y copiar `id`.
2. GET de colección y GET por `doc_id`: 200 y datos coincidentes.
3. Repetir POST con el mismo archivo: 409; no aumenta la colección.
4. POST con `invalido.pdf`: 400; con `excedido.pdf`: 413.
5. PUT con el ID original y `reemplazo.pdf`: 200; mismo ID y `created_at`,
   texto nuevo y `updated_at` presente.
6. Reiniciar el servidor y repetir GET: los datos continúan disponibles.
7. DELETE del ID: 204; GET posterior: 404.

Los archivos de `.demo-etapa1` son muestras del cliente creadas expresamente
para la presentación. El servidor procesa las cargas en memoria. El comando
de muestras se niega a sobrescribir archivos existentes.

## Arquitectura y decisiones

Las rutas coordinan el contrato HTTP; los servicios reciben/validan el PDF y
extraen texto; el repositorio concentra persistencia y exclusión mutua; los
schemas definen respuestas y `core/config.py` valida el entorno. Esta estructura
separa presentación, lógica y acceso a datos dentro de una aplicación pequeña.

KISS/YAGNI: repositorio documental local, sin infraestructura ajena al alcance.
DRY: POST y PUT comparten recepción y procesamiento; lecturas/escrituras comparten
el contexto de bloqueo. Responsabilidad única: cada capa concentra un motivo de
cambio. La dependencia del repositorio se inyecta con FastAPI; un reemplazo de
TinyDB requerirá mantener su contrato. La valoración cualitativa de los principios
SOLID queda disponible para la defensa del equipo; no se añadieron jerarquías o
interfaces artificiales para esta etapa.

Los puntos de 12 Factor pedidos se cubren con Git como código base, dependencias
declaradas/fijadas y configuración desde entorno. La extracción y el acceso a
disco se ejecutan fuera del bucle asíncrono; una regresión verifica disponibilidad
de `/health` mientras se procesa un PDF lento.

## Alcance y observaciones de entrega

- La revisión técnica automatizada y la preparación de demo están realizadas.
  No se registra una reunión, aprobación de Felipe o evaluación docente que no
  ocurrió. El equipo puede usar este documento para su revisión conjunta.
- Existe evidencia de TDD para las correcciones documentadas; no se puede
  acreditar retroactivamente TDD de todo el historial.
- Sin OCR: un PDF de imágenes puede devolver texto vacío.
- TinyDB está prevista para volúmenes pequeños y un disco local compartido por
  los workers; no ofrece transacciones resistentes a cortes de energía ni
  coordinación entre hosts. El límite de 5 MiB es del PDF comprimido recibido.
- Swagger es la interfaz web disponible. Autenticación, frontend propio y
  despliegue público no forman parte de los requisitos funcionales de esta etapa.
