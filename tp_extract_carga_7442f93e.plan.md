---
name: TP extract carga
overview: Partir el monolito FastAPI en ingest, documents y extract (Go), más gateway Caddy y frontend React+Vite, con 5 réplicas de extract, backpressure, k6/Vegeta e informe para el TP de carga.
todos:
  - id: split-documents
    content: Extraer microservicio documents (CRUD JSON + TinyDB, duplicados, locks); API interna sin recibir PDF
    status: pending
  - id: split-ingest
    content: Extraer microservicio ingest (validación multipart en memoria) que orquesta extract + documents
    status: pending
  - id: go-extract-core
    content: "Módulo Go POST /extract (multipart + body binario), health, MuPDF en memoria, semáforo MAX_INFLIGHT, logs stdout, config por env"
    status: pending
  - id: gateway-caddy
    content: Caddyfile con rutas a frontend, ingest, documents y extract; CORS no hace falta si todo es mismo origen
    status: pending
  - id: react-frontend
    content: SPA React+Vite (listar, subir, ver markdown, actualizar, borrar documentos)
    status: pending
  - id: docker-compose
    content: Dockerfiles + compose full stack; overlay de estrés solo proxy+extract x5 con límites CPU/RAM
    status: pending
  - id: stress-scripts
    content: Scripts k6 spike y Vegeta 50 req/s contra POST /extract; carpeta tests/stress/pdfs para el set oficial
    status: pending
  - id: functional-tests
    content: Adaptar tests de etapa 1 a ingest/documents; contrato extract 200/400/503
    status: pending
  - id: bench-iterate
    content: Baseline y variantes (réplicas, MAX_INFLIGHT) contra PDFs oficiales; no mezclar ingest/frontend en el bench
    status: pending
  - id: informe
    content: Informe técnico (arquitectura de microservicios, cuello de botella, comparativa k6/Vegeta, investigación)
    status: pending
isProject: false
---

# Plan: microservicios, frontend y TP de carga

## Contexto

Hoy hay un monolito FastAPI ([app/main.py](app/main.py)): validación multipart, pypdf, TinyDB y CRUD. El TP de carga exige `POST /extract` stateless, Docker, hasta 5 réplicas y k6/Vegeta. Además se parte **lo actual** en microservicios y se agrega **frontend React + Vite**.

Contrato del TP (HTTP 200):

```json
{ "content": "...markdown...", "page_count": 292 }
```

Restricciones extract: `docker compose up --build`, máximo 5 réplicas, ~1.0 CPU y 512 MB–1 GB por réplica, PDFs oficiales (`tests/stress/pdfs`). Objetivo extra: superar ~25.35 req/s (k6, 0% error) y Vegeta 50 req/s / 30 s (>16.65 req/s completados, >66.53% éxito, mejor latencia).

## Servicios (4 + frontend)

```mermaid
flowchart LR
  browser[React_Vite] --> gw[Caddy_gateway]
  k6[k6_Vegeta] --> gw
  gw --> fe[frontend_static]
  gw -->|POST_PUT_upload| ingest[ingest_FastAPI]
  gw -->|GET_DELETE| docs[documents_FastAPI]
  gw -->|POST_extract| extract[extract_Go_x5]
  ingest --> extract
  ingest --> docs
```

| Servicio | Rol | Stack | Estado |
|---|---|---|---|
| **gateway** | Enrutado, TLS local opcional, único puerto público | Caddy | Stateless |
| **ingest** | Recibir/validar PDF en memoria; orquestar extract + persistencia | FastAPI (código actual de upload) | Stateless |
| **documents** | CRUD de metadatos/texto; duplicados SHA-256; locks TinyDB | FastAPI + TinyDB | Con estado (volumen `db.json`) |
| **extract** | `POST /extract` PDF→Markdown | Go + MuPDF (`go-fitz`) | Stateless; **hasta 5 réplicas** |
| **frontend** | UI web | React + Vite (build estático servido por Caddy o nginx) | Stateless |

k6/Vegeta pegan **solo** a `POST /extract` vía gateway, sin ingest ni TinyDB.

### Flujo de alta de documento (etapa 1, vía UI)

1. Browser `POST /documents/upload` (multipart) → Caddy → **ingest**.
2. Ingest reutiliza [app/services/upload_service.py](app/services/upload_service.py): un solo campo `file`, sin tmp, tope `MAX_FILE_SIZE`.
3. Ingest `POST` el binario a **extract** (`EXTRACT_URL`).
4. Ingest calcula SHA-256, arma el JSON (`filename`, `text` = markdown, `checksum`, `size`) y `POST` a **documents** (`DOCUMENTS_URL`).
5. Documents aplica `create_if_checksum_absent`; 409 si duplicado.
6. Ingest devuelve el `DocumentResponse` actual (`id`, `filename`, `text`, `checksum`, `size`, fechas).

`PUT /documents/{id}` igual: ingest valida archivo, extract, documents `update_if_checksum_absent`.

`GET /documents/`, `GET /documents/{id}`, `DELETE` van directo a **documents** (Caddy por método). Ingest no lee la DB.

### Contrato interno documents

JSON, no PDF. Ejemplo de alta:

- `POST /internal/documents` body: `filename`, `text`, `checksum`, `size`
- Respuestas iguales a [app/schemas/document.py](app/schemas/document.py)

Extract no conoce TinyDB. Documents no conoce PDF.

## Extract (Go) — núcleo del TP

Módulo `extract/`:

- `extract/cmd/server/main.go` — bind `0.0.0.0:$PORT` (8080)
- `internal/http` — `POST /extract`, `GET /health`
- `internal/pdf` — bytes → `{content, page_count}` (markdown por página: `## Página N`)
- `internal/limit` — semáforo `MAX_INFLIGHT` (1–2 por réplica de 1 CPU)

Comportamiento:

- Multipart `file` **o** body `application/pdf` / `octet-stream`.
- `MAX_FILE_SIZE` default **≥ 10 MB** (el set oficial llega a ~9 MB; no usar el 5 MB de etapa 1 en extract).
- Firma `%PDF-`; inválido/cifrado → 400; solo memoria; logs stdout.
- Cola corta: sin slot → **503/429 + Retry-After** (evita timeouts 30 s de Vegeta). Eso no suma éxitos: el plus exige más HTTP 200/s (MuPDF + 5 CPU).

## Frontend React + Vite (`frontend/`)

SPA mismo origen (`http://localhost:8080`):

- Lista de documentos
- Subir PDF y mostrar markdown extraído
- Detalle, reemplazar PDF, borrar
- Estados vacío/error/413/409/503
- Opcional: pantalla “solo extraer” que llama `POST /extract` (útil para demo del TP)

Sin auth. `fetch` a rutas del gateway (`/documents/...`, `/extract`). Build `vite build` copiado a Caddy `file_server` o imagen nginx; Caddy preferible para un solo proxy.

## Gateway (Caddy)

Puerto público único (p. ej. 8080):

- `/` → estáticos del frontend; SPA fallback `try_files`
- `POST /extract*` → `extract:8080`
- `POST,PUT /documents*` → `ingest:8000` (upload/update con archivo)
- `GET,DELETE /documents*` → `documents:8000`
- health de cada upstream

Mismo origen: no CORS. Durante el bench, el proxy no debe spamear disco con bodies.

## Layout del repo

```
extract/                 # Go
services/ingest/         # FastAPI: upload_service + orquestación
services/documents/      # FastAPI: document_repo + GET/DELETE + API interna
frontend/                # React + Vite
Caddyfile
docker-compose.yml
docker-compose.stress.yml
tests/                   # pytest ingest/documents; tests/stress k6/vegeta
app/                     # se migra a services/; no dejar el monolito paralelo
```

Mover (no duplicar) [app/repositories/document_repo.py](app/repositories/document_repo.py), schemas y tests de persistencia a `services/documents`. Mover validación multipart a `services/ingest`. Quitar pypdf del camino de producción (extract Go lo reemplaza); tests de PDF inválido/cifrado pueden vivir en ingest (chequeo de firma) y en extract (MuPDF).

## Docker Compose

**Stack completo** (`docker-compose.yml`): ingest, documents (volumen `db.json`), extract, frontend build, Caddy. Límites en todos para que no se coman la RAM. Extract: `cpus: "1.0"`, `memory: 512M` (1G solo si hace falta).

**Estrés del TP** (`docker-compose.stress.yml`): **solo Caddy + extract × 5**. Ingest, documents y frontend apagados para no restar CPU al benchmark. `deploy.replicas: 5` más `docker compose -f docker-compose.yml -f docker-compose.stress.yml up --build --scale extract=5` (Compose sin Swarm no aplica `replicas` solo).

Un comando de demo: `docker compose up --build`.

Config Twelve-Factor: solo env (`PORT`, `MAX_FILE_SIZE`, `DB_PATH`, `DB_LOCK_TIMEOUT`, `EXTRACT_URL`, `DOCUMENTS_URL`, `MAX_INFLIGHT`).

## Scripts de carga

[tests/stress/](tests/stress/):

- `pdfs/` set **oficial** (`.gitkeep`; el grupo copia los 4 PDF de la cátedra)
- `k6-spike.js`: 10 s → 100 VUs, 20 s sostenidos, 10 s a 0; `POST /extract`
- `vegeta.sh`: 50 req/s × 30 s, timeout 30 s, rotar 4 PDF

## Tests funcionales

- Documents: duplicados, locks, CRUD JSON (adaptar [tests/test_main.py](tests/test_main.py) / [tests/test_requirements.py](tests/test_requirements.py)).
- Ingest: un archivo, 413, no tmp; mock de extract/documents.
- Extract: 200 `content`/`page_count`, 400 inválido, 503 si saturado.
- No exigir compose en CI de etapa 1; CI puede testear servicios aislados.

## Investigación para superar al profesor (solo extract)

1. 1 réplica, `MAX_INFLIGHT=1`, PDF liviano vs pesado.
2. 5 réplicas + Caddy (`compose.stress`).
3. `MAX_INFLIGHT` 1 vs 2 vs 4 (más paralelismo en 1 CPU suele empeorar p95).
4. Sin writes a disco; GOMAXPROCS acorde a 1 CPU.
5. Si hay tiempo: `go-fitz` vs poppler; quedarse con el más estable en el set oficial.
6. Vegeta: más **200 completados**; el rechazo rápido solo para el exceso.

Metas: k6 > 25.35 req/s y ~0% error; Vegeta > 16.65 req/s completados y éxito > 66.53%, p50 < 14.89 s.

## Informe

[docs/informe-tp-carga.md](docs/informe-tp-carga.md): diagrama de microservicios, por qué extract está aislado, cuello de botella (CPU MuPDF vs cola), tablas k6/Vegeta, proceso de investigación. El frontend y el split ingest/documents se describen como arquitectura del sistema; las métricas extra son **solo** de `/extract`.

## Fuera de alcance

- No más de 5 réplicas de extract ni quitar resource limits en el bench.
- No OCR. No auth. No segundo frontend.
- No que ingest/documents participen en k6/Vegeta.
