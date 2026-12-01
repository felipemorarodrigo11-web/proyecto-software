from pathlib import Path
import json

root = Path(__file__).parent
issues = json.loads((root / 'issues.json').read_text(encoding='utf-8-sig'))
board = 'https://github.com/users/TomiCaratti13/projects/3'
for name in ['extract','ingest','documents','web','platform']:
    readme = root / f'dds-pdf-{name}/README.md'
    with readme.open('a', encoding='utf-8') as output:
        output.write(f'\n[Tablero del equipo]({board}) · [Reparto y dependencias](https://github.com/TomiCaratti13/dds-pdf-platform/blob/main/docs/team-plan.md)\n')
        if name in ['ingest','documents']:
            output.write('\n## Desarrollo local\n\n`uv sync --locked` y `uv run --frozen python -m pytest -q`.\n')
            output.write('Crear el directorio de DB_PATH si se usa disco. Copiar .env.example a .env y ajustar URLs locales.\n')
            output.write('Iniciar con `uv run --frozen python -m uvicorn app.main:app --port ' + ('8001' if name=='ingest' else '8002') + '`. Swagger en /docs.\n')
        elif name == 'extract':
            output.write('\n## Desarrollo\n\nGo 1.25 y compilador C para go-fitz. `go test -race ./...`, `go vet ./...`, `go run ./cmd/server`.\nLa alternativa reproducible es `docker build -t dds-pdf-extract .` y `docker run --rm -p 8081:8080 --cpus=1 --memory=512m dds-pdf-extract`.\n')
            output.write('PORT=8080, MAX_FILE_SIZE=12582912, MAX_INFLIGHT=1; configurar GOMAXPROCS=1 bajo una CPU.\nPOST /extract recibe PDF binario o multipart file; GET /health informa vida del proceso.\nMuPDF usa un Document propio por solicitud y el semáforo se toma antes de leer el cuerpo.\n[Licencia de go-fitz/MuPDF](LICENSE): AGPL-3.0.\n')
        elif name == 'web':
            output.write('\n## Desarrollo\n\nNode 22, `npm ci`, `npm run dev`; el proxy de Vite usa el gateway en localhost:8080.\n`npm run build` genera dist. Para la demo completa usar Compose desde platform.\n')
        else:
            output.write('\n## Validación integrada\n\n`uv sync --locked` y `uv run --frozen python tests/smoke.py` con Compose iniciado.\nLa CI clona main de los servicios: al cambiar contratos, coordinar los PRs. Para una entrega, registrar todos los SHA en el informe.\n')

lines = ['# Reparto de tareas y dependencias\n', f'[Tablero público]({board})\n',
         '## Orden de trabajo\n',
         'Primero Tomás completa F1 en orden: contratos → clon limpio → dataset/baseline → checkpoint. F2 depende de ese checkpoint.\n',
         'Después ambos trabajan en paralelo: Tomás extract/ingest/rendimiento, Felipe documents/web/documentación. Cada PR recibe revisión del otro.\n',
         'Las tareas de Felipe llevan etiqueta owner:felipe; GitHub sólo permite asignarlo formalmente después de aceptar las invitaciones.\n',
         '## Fase 1 — Tomás\n']
for phase in [1,2,3,0]:
    if phase==2: lines.append('\n## Fase 2 — paralelo\n')
    if phase==3: lines.append('\n## Fase 3 — ambos\n')
    if phase==0: lines.append('\n## Base inicial\n')
    for issue in issues:
        if issue['phase']==phase:
            lines.append(f"- [{issue['title']}]({issue['url']}) — {issue['owner']}\n")
lines += ['\n## Cómo colaborar\n',
          'Felipe acepta las cinco invitaciones de repos. Ambos clonan platform, ejecutan setup y prueban la base. Tomás confirma el checkpoint F1 antes de abrir el trabajo paralelo.\n',
          'Rama por issue, commits pequeños, PR con evidencia de TDD y pruebas, revisión cruzada y CI verde. Los cambios de contrato se acuerdan en platform.\n',
          'La issue de base es retrospectiva y registra la preparación asistida. Las otras permanecen abiertas para el trabajo real de los integrantes.\n']
(root/'dds-pdf-platform/docs/team-plan.md').write_text('\n'.join(lines),encoding='utf-8')
(root/'dds-pdf-platform/docs/architecture.md').write_text('''# Arquitectura inicial

```mermaid
flowchart LR
  UI[React / PDF Lab] --> GW[Caddy]
  GW -->|POST y PUT| ING[Ingest / FastAPI]
  GW -->|GET y DELETE| DOC[Documents / FastAPI]
  GW -->|POST extract| EXT[Extract / Go + MuPDF]
  ING -->|PDF en memoria| EXT
  ING -->|JSON y SHA-256| DOC
  DOC --> DB[(TinyDB / volumen local)]
```

## Decisiones

- Separación por responsabilidades: documents no procesa PDF; extract no conoce persistencia; ingest coordina y preserva texto plano.
- Un gateway mantiene mismo origen y oculta rutas internas. El frontend no conoce nombres de contenedores.
- Admisión antes de cargar cuerpos: slots limitados en ingest y extract, tamaños máximos y tiempos de red explícitos.
- TinyDB conserva el alcance de etapa 1: una réplica de documents, sin prometer consistencia distribuida.
- Go/MuPDF es la base de investigación. El rendimiento debe demostrarse con los documentos oficiales, no inferirse del lenguaje.
- Compose de estrés es independiente: sólo Caddy + hasta cinco extract, cada uno con 1 CPU / 512 MiB. El proxy también tiene límites.
- Twelve-Factor: repos separados, dependencias fijadas, configuración por entorno, procesos stateless salvo volumen documental, binding de puertos y logs a stdout.

## Calidad y límites

Markdown inicial por páginas; reconstrucción avanzada de tablas y OCR fuera de alcance.
Pruebas unitarias y smoke HTTP real verifican base; regresiones exhaustivas, investigación y defensa permanecen en el backlog.
No se inventan mediciones, TDD histórico ni aprobación docente. La base permite construir evidencia futura.
''',encoding='utf-8')
(root/'dds-pdf-platform/docs/bootstrap-verification.md').write_text('''# Verificación de la base — 21 de octubre de 2026

- Documents: 2 tests de contrato, CRUD, checksum duplicado y reapertura aprobados.
- Ingest: 2 tests de orquestación, texto plano, validación y admisión aprobados.
- Extract: go test -race y go vet aprobados antes del primer build; el Dockerfile ejecuta tests, incluyendo PDF real multipágina y corrupto.
- Web: npm ci/build aprobados; lockfile versionado.
- Docker: cuatro imágenes construidas, cinco servicios iniciados con límites.
- Smoke integrado aprobado a través de Caddy: frontend, extracción binaria/multipart, texto plano, CRUD, 409/400/413/404 y bloqueo de rutas internas.

Esto verifica la base inicial. Dataset oficial, baseline k6/Vegeta, ampliación de regresiones, mejoras de UI y defensa siguen pendientes en issues.
Los archivos PDF de prueba son sintéticos. No se cargaron documentos personales.
''',encoding='utf-8')
print('Guías y enlaces escritos')
