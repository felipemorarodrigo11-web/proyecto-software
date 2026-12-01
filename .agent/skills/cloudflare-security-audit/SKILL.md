---
name: cloudflare-security-audit
description: Auditoría de seguridad integral (Desarrollo Seguro, Edge/Gateway Security estilo Cloudflare WAF/Zero-Trust, OWASP API Top 10, Hardening de Contenedores y Escaneo de Vulnerabilidades en Dependencias) para arquitecturas de microservicios.
---

# Cloudflare & DevSecOps Security Audit Skill

Esta skill guía y automatiza la auditoría de **Desarrollo Seguro** en arquitecturas de microservicios (como **PDF Lab**), combinando controles de borde (Edge / API Gateway como Cloudflare y Traefik), OWASP API Security Top 10, principios Twelve-Factor y análisis de composición de software (SCA / vulnerabilidades en dependencias).

## 1. Checklist de Auditoría por Capas

### A. Capa Edge / API Gateway (Cloudflare & Traefik Reverse Proxy)
1. **Ocultamiento de Topología y Rutas Internas (Zero Trust Network Access):**
   - Bloquear cualquier ruta de administración interna (`/internal/*`) en el proxy inverso antes de llegar a los contenedores con estado (`404 Not Found`).
2. **Protección DoS / DDoS y Rate Limiting en Borde y Servicio:**
   - Aplicar `rateLimit` (Token Bucket) en Gateway (Traefik) y en los microservicios (`429 Too Many Requests` + `Retry-After`).
   - Limitar tamaño máximo de cuerpo (`MAX_FILE_SIZE`) y cabeceras (`MaxHeaderBytes: 8192`) en streaming, cortando conexiones antes de agotar RAM.
   - Aplicar semáforos de admisión (`MAX_INFLIGHT` / Bulkhead) antes de leer el payload (`503 Service Unavailable`).
3. **Cabeceras de Seguridad HTTP (HTTP Security Headers):**
   - `X-Content-Type-Options: nosniff` (evita MIME-sniffing).
   - `X-Frame-Options: DENY` (evita Clickjacking).
   - `Referrer-Policy: no-referrer` (privacidad de rutas/IDs).
   - `Cache-Control: no-store` en respuestas dinámicas de API.

### B. Validación de Entrada y Procesamiento Seguro de Archivos (PDF)
1. **Validación multicapa:** Extensión `.pdf` + firma binaria (`%PDF-`) + parser estricto en memoria (`fitz.NewFromMemory` / `BytesIO`), sin escribir archivos temporales en disco (`SpooledTemporaryFile` prohibido).
2. **Manejo seguro de PDFs con imágenes (Prevención de Pixel Flood / Image Bombs):**
   - Extraer exclusivamente la capa de texto (`doc.Text(i)`) sin decodificar ni rasterizar streams de imágenes (`/Subtype /Image`) a bitmaps en memoria.
   - Detectar y contabilizar imágenes embebidas (`has_images`, `image_count`) sin ejecutar OCR pesado no acotado.
3. **Prevención de XSS en Renderizado Markdown:**
   - Renderizar el Markdown extraído con `react-markdown` sin `rehype-raw`, escapando cualquier etiqueta HTML o `javascript:` embebida en el texto de un PDF malicioso.

### C. Hardening de Contenedores y CI/CD
1. **Usuario sin privilegios (Non-Root):** Todos los `Dockerfile` deben crear y ejecutar bajo un usuario sin privilegios (`USER service`, UID `10001`).
2. **Principio de mínimo privilegio en CI:** Todos los workflows de GitHub Actions declaran `permissions: contents: read`.
3. **Ausencia de secretos en código (12-Factor III):** Ningún token o credencial hardcodeada; configuración 100% vía variables de entorno.

### D. Vulnerabilidades en Dependencias (SCA - Software Composition Analysis)
1. **Lockfiles deterministas obligatorios:**
   - Python: `uv.lock` (`uv sync --locked --no-dev`)
   - Go: `go.sum` (`go mod download`)
   - Node.js: `package-lock.json` (`npm ci`)
2. **Escaneo automatizado en CI:**
   - Go: `govulncheck ./...`
   - Python: `uvx pip-audit`
   - Node.js: `npm audit --omit=dev --audit-level=high`

## 2. Ejecución Automatizada de la Auditoría

Para verificar programáticamente todos los controles sobre los 5 repositorios del proyecto, ejecutar:

```powershell
python tp-microservices/dds-pdf-platform/scripts/security_audit.py
```
