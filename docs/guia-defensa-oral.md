# Guía de Preguntas y Respuestas — Defensa Oral

---

## Bloque 1: Monolito (Etapa 1), Principios y TDD

### 1. ¿Te pidió algún análisis o cambio en el monolito? ¿Lo hiciste? ¿Tenía razón o no?

**Respuesta:** Sí, hicimos una auditoría de cumplimiento sobre el monolito FastAPI de la Etapa 1 y encontramos tres problemas críticos donde el análisis tenía total razón:

- **Escritura oculta en disco (`UploadFile`):** La consigna prohibía guardar archivos temporales en disco. Usábamos `UploadFile` de FastAPI/Starlette pensando que usar `BytesIO` después bastaba, pero Starlette usa internamente `SpooledTemporaryFile` con un umbral de 1 MB: cualquier PDF de entre 1 MB y 5 MB se volcaba al disco temporal del sistema operativo antes de llegar a nuestro servicio. Lo corregimos implementando `app/services/upload_service.py` con streaming directo en `python-multipart` hacia un buffer `BytesIO` en RAM que corta al instante en `MAX_FILE_SIZE` (`413`).
- **Condición de carrera y corrupción en TinyDB:** Teníamos un `threading.Lock()` en memoria que sólo protegía un proceso, pero no varios workers y además reutilizaba vistas en caché. Lo corregimos en `app/repositories/document_repo.py` usando `filelock` (`db.json.lock`) en una operación atómica `create_if_checksum_absent` y `update_if_checksum_absent`.
- **Bloqueo del Event Loop y texto pegado:** `pypdf` y TinyDB corrían de forma síncrona dentro de endpoints `async def`, bloqueando `/health`, y las páginas se concatenaban sin salto de línea (`\n`). Movimos ambos a `run_in_threadpool` y separamos las páginas con `\n`.

---

### 2. ¿Aplicaste los principios KISS, DRY y YAGNI en el monolito?

**Respuesta:** Sí, en las tres capas:

- **KISS (Keep It Simple, Stupid):** Usamos una arquitectura limpia de 3 capas (Rutas → Servicios → Repositorio con TinyDB) sin introducir ORMs complejos, colas de mensajería ni infraestructura innecesaria para un CRUD documental académico.
- **DRY (Don't Repeat Yourself):** Tanto el alta (`POST /documents/upload`) como el reemplazo (`PUT /documents/{doc_id}`) reutilizan exactamente la misma dependencia de recepción en memoria (`Depends(receive_pdf)`) y la misma función `process_pdf_in_memory`. En el repositorio, todas las lecturas y escrituras comparten el mismo `@contextmanager def _transaction()` para el lock de archivo.
- **YAGNI (You Aren't Gonna Need It):** No agregamos autenticación, OCR, ni bases de datos distribuidas en la Etapa 1 porque no eran parte del requerimiento funcional; nos limitamos estrictamente al alcance pedido.

---

### 3. ¿Cómo hiciste el traslado del monolito a microservicios? ¿Cuántos microservicios te quedaron?

**Respuesta:** Aplicamos una refactorización guiada por el **Patrón Strangler (Estrangulador)** y **Descomposición por Capacidad de Negocio / Responsabilidad Única**.

Nos quedaron **3 microservicios de backend, 1 frontend y 1 API Gateway / Service Discovery** (en 5 repositorios independientes):

- **`dds-pdf-ingest` (FastAPI - Stateless):** Recepción del PDF en memoria, validación multipart y orquestación HTTP.
- **`dds-pdf-extract` (Go + MuPDF - Stateless):** Extracción intensiva en CPU de PDF a texto plano y Markdown (`POST /extract`), escalable hasta 5 réplicas.
- **`dds-pdf-documents` (FastAPI + TinyDB - Stateful):** CRUD de metadatos y texto con control de duplicados SHA-256 (recibe sólo JSON, nunca toca un archivo PDF).
- **`dds-pdf-web` (React + Vite):** Interfaz SPA con Biblioteca CRUD y Laboratorio Markdown.
- **`dds-pdf-platform` (Traefik + Consul + Docker Compose):** Gateway inverso, descubrimiento de servicios y pruebas de carga (k6 / Vegeta).

---

### 4. ¿Aplicaste en los microservicios la misma metodología (TDD) que venías aplicando en el monolito?

**Respuesta:** Sí. Para las correcciones críticas y los contratos de los microservicios seguimos el ciclo **Red → Green → Refactor**:

- Primero escribimos los tests que exponían el fallo o el contrato requerido (por ejemplo, en `tests/test_requirements.py` cuando prohibimos con `monkeypatch` que se llamara a `NamedTemporaryFile` / `SpooledTemporaryFile.rollover` y fallaron 7 de 10 pruebas en la primera corrida, o en Go en `server_test.go` probando que la segunda petición concurrente devuelva `503` sin leer el body).
- Luego implementamos el código mínimo para pasar a verde y refactorizamos manteniendo la CI en GitHub Actions.

---

### 5. ¿Con qué otro principio está relacionado TDD?

**Respuesta:** TDD está directamente relacionado con:

- **YAGNI y KISS:** Al escribir código de producción únicamente para hacer pasar un test que falla, evitás programar código especulativo ("por las dudas").
- **SOLID (especialmente Single Responsibility — SRP y Dependency Inversion — DIP):** Para que una unidad sea fácil de testear en aislamiento (por ejemplo, inyectar `MemoryStorage` en `DocumentRepository`, un `Extractor` mockeado en `server.New` en Go, o `httpx.MockTransport` en `ingest`), el diseño te obliga a desacoplar las dependencias y darle una única responsabilidad a cada módulo.

---

## Bloque 2: Arquitectura, Separación y Comunicación

### 6. ¿Qué arquitectura o estructura utilizaste? ¿Seguiste la misma que en el monolito o la cambiaste?

**Respuesta:**

- En los microservicios Python (`dds-pdf-ingest` y `dds-pdf-documents`) mantuvimos la estructura modular por capas del monolito (`app/core/config.py`, `app/services/`, `app/repositories/`, `app/schemas/`, `app/main.py`), pero recortada únicamente a la responsabilidad de cada servicio (por ejemplo, `documents` no tiene `services/pdf_service.py` e `ingest` no tiene `repositories/document_repo.py`).
- En el microservicio de extracción (`dds-pdf-extract`), al cambiar el stack a Go por rendimiento, adoptamos el layout estándar de Go: `cmd/server/main.go` (entrypoint y configuración) e `internal/server` (transporte HTTP, admisión, caché) + `internal/pdf` (dominio de extracción con MuPDF).

---

### 7. ¿Cómo pensaste la separación del monolito en microservicios? ¿Con qué criterio?

**Respuesta:** Usamos tres criterios técnicos concretos:

1. **Aislamiento del cuello de botella de CPU vs. I/O (Escalabilidad asimétrica):** Extraer texto de un PDF de 9 MB y 292 páginas consume mucha CPU y RAM, mientras que guardar un JSON en base de datos es liviano. Separar `extract` nos permitió cambiarlo a Go + MuPDF y escalarlo a 5 réplicas de 1 CPU / 512 MiB, mientras el resto usa 1 sola réplica.
2. **Separación de Estado (Stateless vs. Stateful):** `extract` e `ingest` son 100% stateless (procesan en RAM y pueden destruirse o multiplicarse sin riesgo). En cambio, `documents` escribe en un archivo local TinyDB (`documents.json`), por lo que debe mantenerse en 1 réplica con su volumen exclusivo (*Database per Service*).
3. **Principio de Responsabilidad Única (SRP):** `documents` no sabe qué es un PDF (sólo valida y persiste JSON + SHA-256); `extract` no sabe que existe una base de datos; `ingest` sólo recibe el multipart y coordina.

---

### 8. ¿Copiaste el código de uno a otro o lo programaste de cero?

**Respuesta:** Fue una combinación razonada:

- **Reutilizamos y adaptamos (no duplicamos)** los módulos que ya estaban probados con TDD en el monolito: `upload_service.py` (el parser multipart en memoria sin archivos temporales) pasó a `dds-pdf-ingest`, y `document_repo.py` + `schemas/document.py` (TinyDB con `filelock` y control de duplicados) pasaron a `dds-pdf-documents`.
- **Programamos desde cero** la capa de orquestación HTTP asíncrona y resiliencia en `dds-pdf-ingest`, el microservicio `dds-pdf-extract` completo en Go + MuPDF, y el frontend `dds-pdf-web` en React + Vite.

---

### 9. ¿Cómo es la comunicación entre los microservicios? ¿Es síncrona o asíncrona?

**Respuesta:** La comunicación es **síncrona sobre HTTP/REST** (aunque implementada con I/O no bloqueante `async/await` y `httpx.AsyncClient` en `ingest`).

**¿Por qué síncrona?** Porque cuando el usuario sube un PDF o usa el laboratorio Markdown, espera en la respuesta HTTP inmediata el resultado de la extracción (`content`, `page_count`, `text`) o el `id` y `checksum` confirmando si el archivo se guardó (`201`) o si era duplicado (`409`).

---

### 10. ¿De qué tipo son los mensajes que se intercambian?

**Respuesta:** Se intercambian dos tipos de payloads sobre HTTP:

- **Hacia `extract` (`POST /extract`):** Payload binario (`application/pdf` o `application/octet-stream` cuando lo llama `ingest` o k6/Vegeta) o `multipart/form-data` (cuando lo llama el navegador).
- **Respuesta de `extract` y comunicación con `documents` (`/internal/documents`):** Mensajes de texto estructurado en formato JSON (`application/json` codificado en UTF-8) siguiendo contratos estrictos (`content`, `page_count`, `text`, `has_images`, `image_count` en `extract`; y `filename`, `text`, `checksum`, `size` hacia `documents`).

---

## Bloque 3: The Twelve-Factor App, Dependencias y Docker Seguro

### 11. ¿Cumplís con el primer factor, el de código base (Codebase)? ¿Por qué? ¿Qué significa?

**Respuesta:**

- **Qué significa:** El **Factor I (Codebase)** establece que debe existir una relación uno a uno entre un repositorio de control de versiones (Git) y cada aplicación/microservicio desplegable. Múltiples servicios no deben compartir el mismo código base en un acoplamiento confuso, y de ese repositorio se generan los distintos despliegues (dev, test, prod).
- **Cómo lo cumplimos:** Cada uno de los 5 componentes (`dds-pdf-extract`, `dds-pdf-ingest`, `dds-pdf-documents`, `dds-pdf-web` y `dds-pdf-platform`) tiene su propio repositorio Git independiente en GitHub con su propio ciclo de CI/CD.

---

### 12. ¿Cumplís con el factor de dependencias (Dependencies)? ¿Qué significa?

**Respuesta:**

- **Qué significa:** El **Factor II (Dependencies)** exige declarar explícitamente y aislar todas las dependencias mediante un manifiesto y no asumir nunca que existen paquetes instalados globalmente en el sistema operativo host.
- **Cómo lo cumplimos:**
  - **En Python (`ingest`, `documents`):** declaradas en `pyproject.toml`, fijadas en `uv.lock` y aisladas en `.venv` dentro del contenedor (`uv sync --frozen --no-dev`).
  - **En Go (`extract`):** declaradas en `go.mod` y verificadas con hashes en `go.sum`, compiladas en un binario estático dentro de un contenedor multi-stage.
  - **En Node (`web`):** declaradas en `package.json` y `package-lock.json` (`npm ci`).

---

### 13. ¿Qué pasa con el versionado de las librerías? ¿Qué sucede si se analizan las dependencias en busca de vulnerabilidades?

**Respuesta:**

- Si en un manifiesto ponés rangos abiertos (como `>=` o `^`) sin un archivo de bloqueo (*lockfile*), cada build podría descargar una versión distinta (*dependency drift*), rompiendo la aplicación o introduciendo un paquete comprometido (*Supply Chain Attack*). Por eso versionamos y commiteamos `uv.lock`, `go.sum` y `package-lock.json`.
- Cuando se analizan las dependencias con herramientas **SCA (Software Composition Analysis)** —que integramos en nuestros workflows de GitHub Actions con `pip-audit` para Python, `govulncheck` para Go y `npm audit` para Node—, el escáner contrasta el árbol exacto de versiones del lockfile contra bases de CVEs (OSV / NVD / GitHub Advisory). Si detecta una vulnerabilidad conocida en una librería directa o transitiva, rompe el pipeline de CI antes de construir la imagen Docker, obligándonos a actualizar la dependencia afectada.

---

### 14. ¿Aplicaste el factor de desechabilidad (Disposability) en tus microservicios? ¿Qué dice? ¿Dónde lo aplicarías?

**Respuesta:**

- **Qué dice el Factor IX (Disposability):** Los procesos deben ser desechables, es decir, deben iniciar rápido y apagarse de forma grácil (*graceful shutdown*) ante una señal `SIGTERM`, liberando recursos y dejando el sistema consistente incluso ante una muerte súbita (`SIGKILL` / OOM).
- **Dónde y cómo lo aplicamos:**
  - **En `dds-pdf-extract` (Go):** Compila a un binario nativo que arranca en milisegundos, no escribe archivos temporales en disco y cierra cada documento MuPDF con `defer doc.Close()`. Si Docker mata o escala una de las 5 réplicas, no queda ningún archivo corrupto.
  - **En `dds-pdf-ingest` y `dds-pdf-documents` (FastAPI):** Usamos el `asynccontextmanager` `lifespan(app)` para cerrar limpiamente el pool de conexiones `httpx.AsyncClient` (`await app.state.client.aclose()`) y el handle de TinyDB (`repo.close()`) al recibir `SIGTERM`.

---

### 15. ¿Pensás que tu Dockerfile es seguro? ¿Le pediste a la IA que lo fuera?

**Respuesta:** Sí, es seguro para el alcance del proyecto porque aplica las 4 buenas prácticas clave de hardening de contenedores, las cuales verificamos y auditamos expresamente (con `scripts/security_audit.py`):

1. **Usuario sin privilegios (Non-root):** Creamos un usuario de sistema `useradd --uid 10001 --create-home service` y ejecutamos `USER service` antes del `CMD`. Si alguien explotara una vulnerabilidad en la app, no tendría permisos de `root` dentro del contenedor.
2. **Multi-stage builds (en `extract` y `web`):** Compilamos en una etapa de build (`golang:1.25-bookworm` / `node:22-alpine`) y copiamos únicamente el binario compilado o los estáticos a una imagen mínima de runtime (`debian:bookworm-slim` / `caddy:2-alpine`), eliminando compiladores y código fuente de la imagen final.
3. **Instalación determinista sin dependencias de desarrollo:** `uv sync --frozen --no-dev` y `.dockerignore` para no filtrar `.env` ni `.git`.
4. **Límites de recursos en Compose:** `cpus` y `mem_limit` explícitos en todos los contenedores para evitar ataques DoS que agoten el host.

---

### 16. ¿Por qué no hay que confiar ciegamente en lo que genera la IA?

**Respuesta:**

- Porque la IA suele priorizar *"código que parece funcionar en el camino feliz"* pero comete omisiones graves en detalles de infraestructura, concurrencia o seguridad.
- **Ejemplo real de nuestro proyecto:** En la primera versión del monolito se usó `UploadFile` de FastAPI y `BytesIO`, que a simple vista parecía procesar todo en memoria, pero ocultaba que Starlette escribía en disco al pasar de 1 MB. Del mismo modo, una IA suele generar `Dockerfile` que corren como `root`, o configurar `deploy.replicas: 5` en Docker Compose sin contemplar cómo resuelve el DNS el proxy inverso, o agregar reintentos ciegos sobre operaciones `POST` no idempotentes. Por eso todo código asistido debe validarse con pruebas que fallen primero (TDD), lectura de la librería subyacente y auditoría de seguridad.

---

## Bloque 4: Traefik, Patrones de Resiliencia y Consul

### 17. ¿Utilizaste Traefik? ¿Qué hace Traefik? ¿Qué funcionalidades tiene?

**Respuesta:**

- Sí, configuramos Traefik (`traefik:v3.2`) como API Gateway y Reverse Proxy en `dds-pdf-platform` (`traefik.yml` y `traefik-dynamic.yml`).
- **Qué hace:** Es el único punto de entrada público (`:8080`) que recibe todas las peticiones de los clientes y las enruta dinámicamente a los microservicios internos según reglas de Path y Método HTTP (`POST`/`PUT /documents/*` → `ingest`, `GET`/`DELETE /documents/*` → `documents`, `POST /extract` → `extract`, `/` → `web`), bloqueando además rutas privadas (`/internal/*` → `404`).
- **Funcionalidades principales que tiene:**
  - Descubrimiento dinámico de servicios (providers de Docker, Consul Catalog, File, Kubernetes).
  - Balanceo de carga (Round Robin, Weighted, Mirroring).
  - Middlewares transversales: Rate Limiting, Retry, Circuit Breaker, Reescritura de rutas (`ReplacePath`/`StripPrefix`), Inyección de cabeceras de seguridad (CORS, HSTS, FrameDeny, Nosniff) y gestión automática de certificados TLS/HTTPS (Let's Encrypt).

---

### 18. ¿Aplicaste el patrón Circuit Breaker (cortocircuito)?

**Respuesta:**

- Sí, lo implementamos en `dds-pdf-ingest/app/services/resilience.py` (`class CircuitBreaker`) con dos instancias independientes (`extract_cb` y `documents_cb`).
- **Cómo funciona:** Tiene los 3 estados clásicos:
  - **`CLOSED` (Cerrado):** Las peticiones pasan normalmente hacia `extract` o `documents`. Si ocurren errores de red, timeouts o respuestas `5xx` consecutivas que alcanzan el umbral (`CB_FAILURE_THRESHOLD = 3`), el circuito salta a `OPEN`. *(Los errores `4xx` del cliente como `400` o `409` no abren el circuito porque el servicio destino está sano).*
  - **`OPEN` (Abierto):** Durante la ventana `CB_RECOVERY_TIMEOUT` (10 s), `ingest` no envía la petición por red, sino que falla rápido (*Fail-Fast*) devolviendo inmediatamente `503 Service Unavailable` con las cabeceras `X-Circuit-State: OPEN` y `Retry-After: 1`. Esto evita saturar al servicio caído y libera hilos en `ingest`.
  - **`HALF_OPEN` (Semi-abierto):** Cumplido el tiempo de enfriamiento, deja pasar una solicitud de prueba: si tiene éxito, vuelve a `CLOSED` y resetea el contador; si falla, vuelve a `OPEN`.

---

### 19. ¿Cuál de los 12 factores resuelve principalmente Traefik?

**Respuesta:** Traefik se apoya y resuelve principalmente el **Factor VII: Asignación de Puertos (Port Binding)** y el **Factor VIII: Concurrencia (Concurrency / Scale-out)** (además del **Factor IV: Backing Services**):

- **Factor VII (Port Binding):** Cada microservicio se auto-exporta escuchando en su propio puerto interno (`:8000` o `:8080`) y Traefik se encarga de hacer el binding del puerto público (`:8080`) y enrutar las solicitudes HTTP hacia los puertos internos de cada contenedor.
- **Factor VIII (Concurrencia):** Cuando escalamos horizontalmente mediante el modelo de procesos (por ejemplo, las 5 réplicas de `extract`), Traefik reparte la carga entre todas las instancias sin que el cliente ni el código de la aplicación tengan que cambiar nada.

---

### 20. ¿Para qué sirve el patrón Retry? ¿Lo aplicás desde tu aplicación o a través de Traefik?

**Respuesta:**

- **Para qué sirve:** Sirve para enmascarar fallas transitorias de red o picos momentáneos de saturación (un contenedor reiniciando o una réplica devolviendo `503` por un microsegundo) reintentando la operación antes de devolver un error al usuario.
- **Dónde lo aplicamos:** Lo tenemos configurado en ambos niveles con un criterio estricto de idempotencia:
  - **En Traefik (`retry-extract` en `traefik-dynamic.yml`):** Configurado con `attempts: 2` e `initialInterval: 50ms` únicamente sobre la ruta `POST /extract` (que es 100% stateless e idempotente).
  - **En la aplicación (`retry_async` en `dds-pdf-ingest`):** Cuando `ingest` llama a `extract`, aplica hasta `MAX_RETRIES=2` con *Exponential Backoff* (`50ms`, `100ms`) sólo ante errores `502`/`503`/`504` o de red. En cambio, hacia `documents` (escritura de base de datos) no reintentamos a ciegas para no duplicar escrituras de resultado incierto.

---

### 21. ¿Estás aplicando Rate Limit?

**Respuesta:** Sí, aplicamos **Rate Limiting** (algoritmo *Token Bucket*) junto con **Bulkhead** (semáforo de concurrencia):

- **Rate Limit por tasa de peticiones (`429 Too Many Requests`):** Configurado en el middleware `rate-limit` de Traefik (`average: 200`, `burst: 200`), en `dds-pdf-ingest` (`TokenBucketRateLimiter`) y en `dds-pdf-extract` (`TokenBucket` en Go). Si un cliente supera la cuota de peticiones por segundo, se rechaza inmediatamente con `429 Too Many Requests` y `Retry-After: 1`.
- **Bulkhead / Concurrencia máxima en vuelo (`503 Service Unavailable`):** Además de la tasa por segundo, `MAX_INFLIGHT` limita cuántos PDFs se están procesando simultáneamente en memoria para proteger los 512 MiB de RAM de cada contenedor.

---

### 22. ¿Te acordás qué hacía el patrón Saga? ¿Por qué no lo aplicamos?

> **Nota:** Atención a cómo responder esta pregunta clave del profesor.

**Respuesta:**

- **Qué hace el patrón SAGA:** Resuelve las transacciones distribuidas cuando una operación de negocio modifica datos en múltiples microservicios donde cada uno tiene su propia base de datos (sin poder usar un *Two-Phase Commit* ACID tradicional). Divide la operación en una secuencia de transacciones locales ($T_1, T_2, \dots, T_n$) coordinadas por **Coreografía** (eventos) u **Orquestación** (un coordinador central). Si el paso $T_k$ falla, la SAGA ejecuta transacciones compensatorias ($C_{k-1}, \dots, C_1$) en orden inverso para deshacer los cambios ya confirmados en las bases de datos anteriores y alcanzar consistencia eventual.
- **Por qué en nuestro flujo principal no haría falta una SAGA compleja (y cómo lo contemplamos):**
  - Porque en nuestra arquitectura sólo un microservicio tiene estado y base de datos (`dds-pdf-documents` con TinyDB), mientras que `dds-pdf-extract` es 100% stateless (de sólo lectura/transformación en memoria).
  - En la teoría de Sagas de Chris Richardson, el paso de `extract` es un *Read-only / Retriable step* que no modifica ninguna base de datos, y la escritura en `documents` es la *Pivot Transaction* al final del flujo. Si `extract` falla, todavía no se escribió nada en ninguna base de datos, por lo que no hay nada que compensar.
  - Aun así, en `dds-pdf-ingest` estructuramos el coordinador mediante la clase `SagaOrchestrator` (`resilience.py`) con su método `compensate_persist` (`DELETE /documents/{id}`) demostrado en tests unitarios por si se agrega un tercer paso posterior al guardado en base de datos.

---

### 23. ¿Qué hace Consul? ¿Qué te resuelve?

**Respuesta:** HashiCorp Consul es una herramienta de **Service Discovery** (Descubrimiento de Servicios), **Health Checking** (Monitoreo de Salud) y **Configuración distribuida** (Key/Value Store).

**Qué nos resuelve:**

- En una arquitectura de microservicios con contenedores efímeros y réplicas que suben, bajan o cambian de IP dinámicamente, evita tener direcciones IP fijas cableadas en el código.
- Mantiene un catálogo centralizado de servicios (`dds-pdf-extract`, `dds-pdf-ingest`, `dds-pdf-documents`, `dds-pdf-web`) y ejecuta Health Checks HTTP activos cada 10 segundos contra el endpoint `/health` de cada contenedor. Si una instancia deja de responder `200 OK`, Consul la marca como `critical`/`unhealthy` para que el balanceador o los consumidores dejen de enviarle tráfico automáticamente.

---

### 24. ¿Por qué hiciste un microservicio de configuración que centraliza la conexión con Consul? ¿Cuál es tu defensa de esa decisión?

**Respuesta (Defensa arquitectónica de centralizar vs. acoplar cada servicio a Consul):**

Hay dos formas de conectar los servicios con Consul: que cada microservicio importe el SDK de Consul, o centralizar la resolución/configuración (a través de un servicio orquestador/configurador o en la capa de plataforma/gateway como hicimos en `dds-pdf-platform` + `consul/services.json` e `ingest`).

La defensa técnica de centralizarlo tiene **3 argumentos fuertes** (y **1 trade-off** que conviene mencionar):

1. **Desacoplamiento e independencia tecnológica (Principio de Responsabilidad Única / Patrón Sidecar o Config Server):** Si tenés microservicios políglotas (en nuestro caso Python en `ingest`/`documents`, Go en `extract` y React en `web`), centralizar el registro y la configuración evita ensuciar el código de dominio de cada lenguaje con librerías cliente de Consul. `extract` y `documents` se mantienen puros siguiendo el Factor III (leen variables de entorno estándar).
2. **DRY (No repetir lógica de infraestructura):** Si mañana cambiás Consul por otro registro (como Etcd, Eureka o DNS nativo de Kubernetes), sólo tocás un único punto de configuración/plataforma en lugar de reescribir y redesplegar los 5 microservicios.
3. **Trade-off (demuestra madurez técnica en el oral):** La desventaja de centralizar en un único servicio de configuración es que si se cae o se satura durante el arranque, puede convertirse en un *Single Point of Failure (SPOF)* o cuello de botella, por lo que debe cachear las configuraciones en memoria y tener alta disponibilidad.

---

### 25. Si no podés tocar el `docker-compose` porque lo administra otra persona (ej. el equipo de DevOps/Infraestructura), ¿cómo harías para que Traefik deje de manejar tu microservicio?

**Respuesta:** Existen dos mecanismos directos sin tocar el `docker-compose.yml`:

1. **A través del Health Check de tu propio microservicio (o desregistrándolo en Consul):**
   - Tanto Traefik como Consul consultan periódicamente el endpoint `GET /health` de tu microservicio para saber si está apto para recibir tráfico.
   - Si desde el código de tu propio microservicio hacés que `GET /health` devuelva un código de error HTTP (por ejemplo `503 Service Unavailable` en lugar de `200 OK`), o si tu servicio envía una petición de *deregister / maintenance mode* a la API de Consul (`/v1/agent/service/maintenance/{service_id}?enable=true`), Consul y Traefik sacan automáticamente a tu microservicio del pool de ruteo y balanceo sin tocar una sola línea del `docker-compose.yml`.
2. **Si Traefik usa un proveedor de configuración dinámica externo (File Provider como nuestro `traefik-dynamic.yml` o Consul KV Store):**
   - Se deshabilita o elimina el router/service correspondiente en el archivo dinámico o en el Key-Value de Consul, y Traefik recarga la configuración en caliente (*Hot Reload*) sin reiniciar contenedores ni modificar el `docker-compose.yml`.
