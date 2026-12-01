"""Genera la base multirepo del TP sin modificar la aplicación de etapa 1."""
from pathlib import Path
import shutil
import textwrap

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent
OWNER = "TomiCaratti13"
NAMES = ["extract", "ingest", "documents", "web", "platform"]


def put(repo, path, content):
    target = ROOT / f"dds-pdf-{repo}" / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(textwrap.dedent(content).lstrip("\n"), encoding="utf-8")


for name in NAMES:
    put(name, ".gitignore", """
        .env
        .venv/
        __pycache__/
        .pytest_cache/
        node_modules/
        dist/
        data/
        *.log
        .DS_Store
    """)
    put(name, ".github/pull_request_template.md", """
        ## Problema y resultado
        <!-- Qué cambia y por qué -->
        ## Validación
        <!-- Comandos y resultados reales; adjuntar evidencia cuando corresponda -->
        ## Issue
        <!-- Closes #N o enlace completo si pertenece a otro repositorio -->
    """)
    put(name, "CONTRIBUTING.md", """
        # Trabajo en equipo

        1. Tomar una issue asignada y moverla a En curso en el Project.
        2. Crear rama `feat/numero-descripcion` o `fix/numero-descripcion` desde main.
        3. Agregar primero una prueba que falle cuando se cambie comportamiento.
        4. Implementar, ejecutar pruebas y abrir PR con evidencia y enlace a issue.
        5. Pedir revisión al otro integrante antes de integrar; resolver CI.
        6. Cerrar la issue sólo al verificar sus criterios. No inventar métricas.

        Coordinar cambios de contrato en dds-pdf-platform antes de romper consumidores.
        No incluir PDF privados, tokens, .env ni resultados ficticios en Git.
    """)
    put(name, "README.md", f"""
        # dds-pdf-{name}

        TP Desarrollo de Software · UTN San Rafael · 2026.
        Equipo: Tomás Caratti y Felipe Mora.

        Base inicial ejecutable; las mejoras y experimentos se siguen en issues.
        [Inicio, contratos, ejecución y reparto de tareas](https://github.com/{OWNER}/dds-pdf-platform).
        [Issues](https://github.com/{OWNER}/dds-pdf-{name}/issues).

        La etapa 1 original se conserva en
        [proyecto-software](https://github.com/felipemorarodrigo11-web/proyecto-software).
    """)


def python_base(repo, dependencies):
    put(repo, "pyproject.toml", f'''
        [project]
        name = "dds-pdf-{repo}"
        version = "0.1.0"
        requires-python = ">=3.12"
        dependencies = {dependencies!r}

        [dependency-groups]
        dev = ["httpx>=0.28", "pytest>=9", "pytest-asyncio>=1", "pypdf>=6"]

        [tool.pytest.ini_options]
        asyncio_mode = "auto"
        testpaths = ["tests"]
    '''.replace("'", '"'))
    put(repo, "Dockerfile", """
        FROM python:3.12-slim
        COPY --from=ghcr.io/astral-sh/uv:0.11.32 /uv /usr/local/bin/uv
        WORKDIR /app
        COPY pyproject.toml uv.lock ./
        RUN uv sync --frozen --no-dev
        COPY app ./app
        RUN useradd --uid 10001 --create-home service && mkdir /data && chown service /data
        USER service
        EXPOSE 8000
        CMD [".venv/bin/python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
    """)
    put(repo, ".dockerignore", ".git\n.venv\n__pycache__\n.pytest_cache\n.env\ndata\n")
    put(repo, ".github/workflows/ci.yml", """
        name: CI
        on: [push, pull_request]
        permissions:
          contents: read
        jobs:
          tests:
            runs-on: ubuntu-latest
            steps:
              - uses: actions/checkout@v4
              - uses: astral-sh/setup-uv@v6
                with:
                  version: '0.11.32'
              - run: uv sync --locked --python 3.12
              - run: uv run --frozen python -m pytest -q
              - run: docker build -t service-check .
    """)
    put(repo, "app/__init__.py", "")
    put(repo, "tests/__init__.py", "")


python_base("documents", ["fastapi", "uvicorn", "tinydb>=4.8.2", "filelock>=3.16", "pydantic-settings"])
for rel in ["repositories/document_repo.py", "schemas/document.py", "core/config.py"]:
    target = ROOT / "dds-pdf-documents/app" / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE / "app" / rel, target)
put("documents", ".env.example", "DB_PATH=data/documents.json\nDB_LOCK_TIMEOUT=10\n")
put("documents", "app/main.py", '''
    """Persistencia documental; recibe JSON y nunca recibe archivos PDF."""
    from contextlib import asynccontextmanager
    from fastapi import FastAPI, HTTPException, Response
    from fastapi.responses import JSONResponse
    from pydantic import BaseModel, Field
    from app.repositories.document_repo import DocumentRepository, DuplicateChecksumError, RepositoryBusyError
    from app.schemas.document import DocumentResponse

    repo = DocumentRepository()

    @asynccontextmanager
    async def lifespan(app):
        yield
        repo.close()

    app = FastAPI(title="PDF Documents", lifespan=lifespan)

    class DocumentInput(BaseModel):
        filename: str = Field(min_length=1, max_length=255)
        text: str
        checksum: str = Field(pattern=r"^[0-9a-f]{64}$")
        size: int = Field(gt=0)

    @app.exception_handler(RepositoryBusyError)
    async def busy(request, error):
        return JSONResponse(status_code=503, content={"detail": "Base ocupada"}, headers={"Retry-After": "1"})

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "documents"}

    @app.get("/documents/", response_model=list[DocumentResponse])
    def listing():
        return repo.get_all()

    @app.get("/documents/{doc_id}", response_model=DocumentResponse)
    def detail(doc_id: str):
        doc = repo.get_by_id(doc_id)
        if doc is None:
            raise HTTPException(404, "Documento no encontrado")
        return doc

    @app.delete("/documents/{doc_id}", status_code=204)
    def delete(doc_id: str):
        if not repo.delete(doc_id):
            raise HTTPException(404, "Documento no encontrado")
        return Response(status_code=204)

    @app.post("/internal/documents", status_code=201, response_model=DocumentResponse)
    def create(data: DocumentInput):
        doc = repo.create_if_checksum_absent(data.model_dump())
        if doc is None:
            raise HTTPException(409, "El archivo ya existe")
        return doc

    @app.put("/internal/documents/{doc_id}", response_model=DocumentResponse)
    def replace(doc_id: str, data: DocumentInput):
        try:
            doc = repo.update_if_checksum_absent(doc_id, data.model_dump())
        except DuplicateChecksumError:
            raise HTTPException(409, "El archivo ya existe")
        if doc is None:
            raise HTTPException(404, "Documento no encontrado")
        return doc
''')
put("documents", "tests/test_api.py", '''
    import hashlib
    from fastapi.testclient import TestClient
    from app import main
    from app.repositories.document_repo import DocumentRepository

    def test_crud_duplicate_and_persistence(tmp_path, monkeypatch):
        path = str(tmp_path / "documents.json")
        monkeypatch.setattr(main, "repo", DocumentRepository(path))
        data = {"filename": "a.pdf", "text": "Texto original", "checksum": hashlib.sha256(b"a").hexdigest(), "size": 1}
        with TestClient(main.app) as client:
            response = client.post("/internal/documents", json=data)
            assert response.status_code == 201
            original = response.json()
            assert client.post("/internal/documents", json=data).status_code == 409
            assert len(client.get("/documents/").json()) == 1
            updated = client.put("/internal/documents/" + original["id"], json={**data, "text": "Nuevo"})
            assert updated.status_code == 200
            assert updated.json()["created_at"] == original["created_at"]
            assert updated.json()["updated_at"]
            assert DocumentRepository(path).get_by_id(original["id"])["text"] == "Nuevo"
            assert client.delete("/documents/" + original["id"]).status_code == 204
            assert client.get("/documents/" + original["id"]).status_code == 404

    def test_invalid_checksum_rejected():
        with TestClient(main.app) as client:
            assert client.post("/internal/documents", json={"filename":"x", "text":"", "checksum":"bad", "size":1}).status_code == 422
''')

python_base("ingest", ["fastapi", "uvicorn", "httpx>=0.28", "python-multipart", "pydantic-settings"])
put("ingest", "app/core/__init__.py", "")
put("ingest", "app/core/config.py", '''
    from pydantic import Field
    from pydantic_settings import BaseSettings, SettingsConfigDict

    class Settings(BaseSettings):
        MAX_FILE_SIZE: int = Field(default=5 * 1024 * 1024, gt=0)
        MAX_INFLIGHT: int = Field(default=4, gt=0)
        EXTRACT_URL: str = "http://extract:8080"
        DOCUMENTS_URL: str = "http://documents:8000"
        UPSTREAM_TIMEOUT: float = Field(default=20, gt=0)
        model_config = SettingsConfigDict(env_file=".env")

    settings = Settings()
''')
target = ROOT / "dds-pdf-ingest/app/services/upload_service.py"
target.parent.mkdir(parents=True, exist_ok=True)
shutil.copyfile(SOURCE / "app/services/upload_service.py", target)
put("ingest", ".env.example", "MAX_FILE_SIZE=5242880\nMAX_INFLIGHT=4\nEXTRACT_URL=http://localhost:8081\nDOCUMENTS_URL=http://localhost:8002\nUPSTREAM_TIMEOUT=20\n")
put("ingest", "app/main.py", '''
    """Recibe PDF en memoria y coordina servicios con tiempos máximos explícitos."""
    import asyncio
    import hashlib
    from contextlib import asynccontextmanager
    import httpx
    from fastapi import FastAPI, Depends, HTTPException, UploadFile
    from starlette.responses import JSONResponse
    from app.core.config import settings
    from app.services.upload_service import receive_pdf, PDF_UPLOAD_BODY

    @asynccontextmanager
    async def lifespan(app):
        app.state.client = httpx.AsyncClient(timeout=httpx.Timeout(settings.UPSTREAM_TIMEOUT, connect=3), trust_env=False)
        app.state.slots = asyncio.Queue(maxsize=settings.MAX_INFLIGHT)
        for _ in range(settings.MAX_INFLIGHT):
            app.state.slots.put_nowait(True)
        yield
        await app.state.client.aclose()

    app = FastAPI(title="PDF Ingest", lifespan=lifespan)

    async def admission():
        # Admisión antes de recibir el cuerpo: acota archivos simultáneos en RAM.
        try:
            app.state.slots.get_nowait()
        except asyncio.QueueEmpty:
            raise HTTPException(503, "Servicio ocupado", headers={"Retry-After": "1"})
        try:
            yield
        finally:
            app.state.slots.put_nowait(True)

    @app.get("/health")
    async def health():
        return {"status": "ok", "service": "ingest"}

    async def orchestrate(file: UploadFile, doc_id: str | None = None):
        if not (file.filename or "").lower().endswith(".pdf"):
            raise HTTPException(400, "Se requiere extensión PDF")
        content = await file.read()
        if not content.startswith(b"%PDF-"):
            raise HTTPException(400, "Firma PDF inválida")
        try:
            extracted = await app.state.client.post(settings.EXTRACT_URL + "/extract", content=content, headers={"Content-Type": "application/pdf"})
            if extracted.status_code != 200:
                status = extracted.status_code if extracted.status_code in (400, 413, 429, 503) else 502
                return JSONResponse(status_code=status, content={"detail": "No se pudo extraer el PDF"}, headers={"Retry-After": "1"} if status in (429,503) else {})
            result = extracted.json()
            # /extract ofrece text además de Markdown: conserva el contrato de etapa 1.
            data = {"filename": file.filename, "text": result["text"], "checksum": hashlib.sha256(content).hexdigest(), "size": len(content)}
            url = settings.DOCUMENTS_URL + "/internal/documents"
            response = await (app.state.client.post(url, json=data) if doc_id is None else app.state.client.put(url + "/" + doc_id, json=data))
            if response.status_code not in (200,201,404,409,422,503):
                raise HTTPException(502, "Respuesta inesperada de documents")
            return JSONResponse(status_code=response.status_code, content=response.json(), headers={"Retry-After":"1"} if response.status_code == 503 else {})
        except httpx.TimeoutException:
            raise HTTPException(504, "Tiempo de espera del servicio agotado")
        except httpx.RequestError:
            raise HTTPException(502, "Servicio dependiente no disponible")
        except (ValueError, KeyError, TypeError):
            raise HTTPException(502, "Contrato de respuesta inválido")

    @app.post("/documents/upload", dependencies=[Depends(admission)], openapi_extra=PDF_UPLOAD_BODY)
    async def upload(file: UploadFile = Depends(receive_pdf)):
        return await orchestrate(file)

    @app.put("/documents/{doc_id}", dependencies=[Depends(admission)], openapi_extra=PDF_UPLOAD_BODY)
    async def replace(doc_id: str, file: UploadFile = Depends(receive_pdf)):
        return await orchestrate(file, doc_id)
''')
put("ingest", "tests/test_api.py", '''
    import httpx
    from fastapi.testclient import TestClient
    from app.main import app

    def test_orchestration_plain_text_and_checksum():
        calls = []
        def handler(request):
            calls.append(request)
            if request.url.path == "/extract":
                return httpx.Response(200, json={"content":"## Página 1", "text":"Texto", "page_count":1})
            return httpx.Response(201, json={"id":"123", "text":"Texto"})
        with TestClient(app) as client:
            previous = app.state.client
            app.state.client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
            assert client.post("/documents/upload", files={"file":("a.pdf", b"%PDF-example")}).status_code == 201
            assert b'"text":"Texto"' in calls[1].content
            app.state.client = previous

    def test_invalid_and_busy_are_rejected_before_extraction():
        with TestClient(app) as client:
            assert client.post("/documents/upload", files={"file":("a.pdf", b"bad")}).status_code == 400
            tokens = [app.state.slots.get_nowait() for _ in range(app.state.slots.qsize())]
            assert client.post("/documents/upload", files={"file":("a.pdf", b"%PDF-test")}).status_code == 503
            for token in tokens:
                app.state.slots.put_nowait(token)
''')

# Extract: módulo Go, MuPDF por documento y admisión anterior a la lectura del cuerpo.
put("extract", "go.mod", "module github.com/TomiCaratti13/dds-pdf-extract\n\ngo 1.24.0\n\nrequire github.com/gen2brain/go-fitz v1.28.2\n")
put("extract", "Dockerfile", '''
    FROM golang:1.25-bookworm AS build
    WORKDIR /src
    COPY go.mod go.sum ./
    RUN go mod download
    COPY . .
    RUN CGO_ENABLED=1 go test ./... && CGO_ENABLED=1 go build -trimpath -o /extract ./cmd/server
    FROM debian:bookworm-slim
    RUN useradd --uid 10001 --create-home service
    COPY --from=build /extract /usr/local/bin/extract
    USER service
    EXPOSE 8080
    CMD ["/usr/local/bin/extract"]
''')
put("extract", ".dockerignore", ".git\n.env\n*.log\n")
put("extract", ".env.example", "PORT=8080\nMAX_FILE_SIZE=12582912\nMAX_INFLIGHT=1\nGOMAXPROCS=1\n")
put("extract", "internal/pdf/extract.go", '''
    package pdf

    import (
        "fmt"
        "strings"
        "github.com/gen2brain/go-fitz"
    )

    type Result struct {
        Content string `json:"content"`
        PageCount int `json:"page_count"`
        Text string `json:"text"`
    }

    func Extract(data []byte) (Result, error) {
        doc, err := fitz.NewFromMemory(data)
        if err != nil { return Result{}, err }
        defer doc.Close()
        pages := make([]string, 0, doc.NumPage())
        markdown := make([]string, 0, doc.NumPage())
        for i:=0; i<doc.NumPage(); i++ {
            text, err := doc.Text(i)
            if err != nil { return Result{}, err }
            text = strings.TrimSpace(text)
            pages = append(pages, text)
            markdown = append(markdown, fmt.Sprintf("## Página %d\\n\\n%s", i+1, text))
        }
        return Result{Content:strings.Join(markdown,"\\n\\n"), PageCount:doc.NumPage(), Text:strings.TrimSpace(strings.Join(pages,"\\n"))}, nil
    }
''')
put("extract", "internal/server/server.go", '''
    package server

    import (
        "bytes"
        "encoding/json"
        "errors"
        "io"
        "log/slog"
        "mime"
        "net/http"
        "time"
        "github.com/TomiCaratti13/dds-pdf-extract/internal/pdf"
    )

    type Extractor func([]byte) (pdf.Result,error)
    type Server struct { slots chan struct{}; max int64; extract Extractor }

    func New(max int64, concurrency int, extract Extractor) http.Handler {
        s := &Server{slots:make(chan struct{},concurrency), max:max, extract:extract}
        mux:=http.NewServeMux()
        mux.HandleFunc("GET /health",func(w http.ResponseWriter,r *http.Request){ reply(w,200,map[string]string{"status":"ok","service":"extract"}) })
        mux.HandleFunc("POST /extract",s.handle)
        return mux
    }

    func reply(w http.ResponseWriter,status int,data any) {
        w.Header().Set("Content-Type","application/json")
        w.WriteHeader(status)
        _ = json.NewEncoder(w).Encode(data)
    }
    func fail(w http.ResponseWriter,status int,message string) { reply(w,status,map[string]string{"detail":message}) }

    func (s *Server) handle(w http.ResponseWriter,r *http.Request) {
        select { case s.slots<-struct{}{}: defer func(){<-s.slots}()
        default: w.Header().Set("Retry-After","1"); fail(w,503,"Servicio ocupado"); return }
        started:=time.Now()
        defer func(){slog.Info("extract", "duration_ms",time.Since(started).Milliseconds())}()
        r.Body=http.MaxBytesReader(w,r.Body,s.max+64*1024)
        media,_,err:=mime.ParseMediaType(r.Header.Get("Content-Type"))
        if err!=nil { fail(w,415,"Content-Type inválido"); return }
        var data []byte
        if media=="multipart/form-data" {
            reader,e:=r.MultipartReader()
            if e!=nil { fail(w,400,"Multipart inválido"); return }
            part,e:=reader.NextPart()
            if e!=nil || part.FormName()!="file" || part.FileName()=="" { fail(w,400,"Se requiere file"); return }
            data,err=io.ReadAll(io.LimitReader(part,s.max+1))
            if err==nil && int64(len(data))<=s.max {
                _,e=reader.NextPart()
                if e!=io.EOF { fail(w,400,"Se admite un único archivo completo"); return }
            }
        } else if media=="application/pdf" || media=="application/octet-stream" {
            data,err=io.ReadAll(io.LimitReader(r.Body,s.max+1))
        } else { fail(w,415,"Se requiere PDF o multipart"); return }
        var tooLarge *http.MaxBytesError
        if int64(len(data))>s.max || errors.As(err,&tooLarge) { fail(w,413,"PDF demasiado grande"); return }
        if err!=nil || !bytes.HasPrefix(data,[]byte("%PDF-")) { fail(w,400,"PDF inválido"); return }
        result,err:=s.extract(data)
        if err!=nil { fail(w,400,"PDF inválido o cifrado"); return }
        reply(w,200,result)
    }
''')
put("extract", "cmd/server/main.go", '''
    package main

    import (
        "log/slog"
        "net/http"
        "os"
        "strconv"
        "time"
        "github.com/TomiCaratti13/dds-pdf-extract/internal/pdf"
        "github.com/TomiCaratti13/dds-pdf-extract/internal/server"
    )
    func positive(name string, fallback int) int {
        value:=os.Getenv(name); if value=="" {return fallback}
        n,err:=strconv.Atoi(value); if err!=nil || n<1 {slog.Error("Configuración inválida","variable",name);os.Exit(1)}
        return n
    }
    func main() {
        slog.SetDefault(slog.New(slog.NewJSONHandler(os.Stdout,nil)))
        port:=positive("PORT",8080)
        handler:=server.New(int64(positive("MAX_FILE_SIZE",12*1024*1024)),positive("MAX_INFLIGHT",1),pdf.Extract)
        srv:=&http.Server{Addr:":"+strconv.Itoa(port),Handler:handler,ReadHeaderTimeout:5*time.Second,ReadTimeout:30*time.Second,WriteTimeout:30*time.Second,IdleTimeout:60*time.Second,MaxHeaderBytes:8192}
        slog.Info("starting","port",port)
        if err:=srv.ListenAndServe(); err!=nil && err!=http.ErrServerClosed {slog.Error("server stopped","error",err);os.Exit(1)}
    }
''')
put("extract", "internal/server/server_test.go", '''
    package server
    import (
        "bytes"
        "encoding/json"
        "net/http/httptest"
        "testing"
        "github.com/TomiCaratti13/dds-pdf-extract/internal/pdf"
    )
    func TestContractAndValidation(t *testing.T) {
        handler:=New(10,1,func(data []byte)(pdf.Result,error){return pdf.Result{Content:"## Página 1",PageCount:1,Text:"Texto"},nil})
        for _,tc:=range []struct{body string;code int}{{"%PDF-ok",200},{"bad",400},{"%PDF-1234567890",413}} {
            req:=httptest.NewRequest("POST","/extract",bytes.NewBufferString(tc.body));req.Header.Set("Content-Type","application/pdf")
            w:=httptest.NewRecorder();handler.ServeHTTP(w,req)
            if w.Code!=tc.code {t.Fatalf("want %d got %d: %s",tc.code,w.Code,w.Body)}
            if w.Code==200 {var result pdf.Result;_ = json.Unmarshal(w.Body.Bytes(),&result);if result.PageCount!=1 || result.Content=="" {t.Fatal("invalid contract")}}
        }
    }
    func TestAdmissionRejectsWithoutReading(t *testing.T) {
        entered:=make(chan struct{}); release:=make(chan struct{})
        handler:=New(100,1,func(data []byte)(pdf.Result,error){close(entered);<-release;return pdf.Result{},nil})
        done:=make(chan struct{})
        go func(){defer close(done);req:=httptest.NewRequest("POST","/extract",bytes.NewBufferString("%PDF-test"));req.Header.Set("Content-Type","application/pdf");handler.ServeHTTP(httptest.NewRecorder(),req)}()
        <-entered
        req:=httptest.NewRequest("POST","/extract",bytes.NewBufferString("%PDF-test"));req.Header.Set("Content-Type","application/pdf")
        w:=httptest.NewRecorder();handler.ServeHTTP(w,req)
        close(release);<-done
        if w.Code!=503 || w.Header().Get("Retry-After")=="" {t.Fatal("missing backpressure")}
    }
''')
put("extract", ".github/workflows/ci.yml", '''
    name: CI
    on: [push, pull_request]
    permissions:
      contents: read
    jobs:
      tests:
        runs-on: ubuntu-latest
        steps:
          - uses: actions/checkout@v4
          - uses: actions/setup-go@v5
            with:
              go-version: '1.25'
          - run: go test -race ./...
          - run: go vet ./...
          - run: docker build -t extract-check .
''')

# UI: vista funcional; mejoras visuales y de accesibilidad quedan en issues.
put("web", "package.json", '''
    {"name":"dds-pdf-web","version":"0.1.0","private":true,"type":"module",
     "scripts":{"dev":"vite --host 0.0.0.0","build":"vite build","preview":"vite preview --host 0.0.0.0"},
     "dependencies":{"react":"^19.1.0","react-dom":"^19.1.0","react-markdown":"^10.1.0"},
     "devDependencies":{"vite":"^7.1.0"}}
''')
put("web", "index.html", '<!doctype html><html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>PDF Lab · UTN</title></head><body><div id="root"></div><script type="module" src="/src/main.jsx"></script></body></html>')
put("web", "src/main.jsx", '''
    import React, {useEffect, useState} from 'react';
    import {createRoot} from 'react-dom/client';
    import Markdown from 'react-markdown';
    import './style.css';

    function App() {
      const [docs,setDocs]=useState([]), [selected,setSelected]=useState(null);
      const [busy,setBusy]=useState(false), [message,setMessage]=useState(''), [mode,setMode]=useState('documents');
      const [extraction,setExtraction]=useState(null);
      async function api(path,options={}) {
        const response=await fetch(path,options);
        if(!response.ok) {let detail;try{detail=(await response.json()).detail}catch{}throw Error(typeof detail==='string'?detail:`Error HTTP ${response.status}`)}
        return response.status===204?null:response.json();
      }
      async function refresh(){setDocs(await api('/documents/'))}
      useEffect(()=>{refresh().catch(e=>setMessage(e.message))},[]);
      async function submit(event){
        event.preventDefault();setBusy(true);setMessage('');
        const form=new FormData(event.currentTarget);
        try {
          if(mode==='extract') {setExtraction(await api('/extract',{method:'POST',body:form}));setMessage('Extracción completada')}
          else {const result=await api(selected?`/documents/${selected.id}`:'/documents/upload',{method:selected?'PUT':'POST',body:form});await refresh();setSelected(result);setMessage('Documento guardado')}
        }catch(e){setMessage(e.message)}finally{setBusy(false)}
      }
      async function remove(){
        if(!selected || !window.confirm('¿Eliminar este documento?'))return;
        setBusy(true);try{await api(`/documents/${selected.id}`,{method:'DELETE'});setSelected(null);await refresh();setMessage('Documento eliminado')}catch(e){setMessage(e.message)}finally{setBusy(false)}
      }
      return <main>
        <header><span className="eyebrow">UTN · DESARROLLO DE SOFTWARE 2026</span><h1>PDF Lab<span>.</span></h1><p>Del documento al texto. Un laboratorio de microservicios.</p></header>
        <nav aria-label="Modo de trabajo"><button aria-pressed={mode==='documents'} onClick={()=>setMode('documents')}>Biblioteca</button><button aria-pressed={mode==='extract'} onClick={()=>setMode('extract')}>Extracción a Markdown</button></nav>
        <p role="status" aria-live="polite">{busy?'Procesando…':message}</p>
        <section className="workspace"><aside><h2>{mode==='documents'?'Documentos':'Laboratorio'}</h2>
          {mode==='documents'&&<><button onClick={()=>setSelected(null)}>+ Nuevo documento</button><ul>{docs.map(doc=><li key={doc.id}><button aria-pressed={selected?.id===doc.id} onClick={()=>setSelected(doc)}>{doc.filename}<small>{(doc.size/1024).toFixed(1)} KiB</small></button></li>)}</ul>{!docs.length&&<p>Tu biblioteca está vacía. Subí el primer PDF.</p>}</>}
          <p>La biblioteca conserva texto y metadatos. El laboratorio devuelve Markdown sin guardar el documento.</p></aside>
          <article><h2>{mode==='extract'?'Extraer sin guardar':selected?'Reemplazar documento':'Subir PDF'}</h2>
            <form onSubmit={submit}><label htmlFor="pdf">Archivo PDF · {mode==='extract'?'hasta 12 MiB':'hasta 5 MiB'}</label><input id="pdf" name="file" type="file" accept="application/pdf,.pdf" required disabled={busy}/><button disabled={busy} type="submit">{mode==='extract'?'Extraer':selected?'Reemplazar':'Guardar documento'}</button></form>
            {mode==='documents'&&selected&&<><div className="details"><h3>{selected.filename}</h3><button className="danger" disabled={busy} onClick={remove}>Eliminar</button></div><small>ID: {selected.id}<br/>SHA-256: {selected.checksum}</small><pre>{selected.text||'Este PDF no contiene una capa de texto.'}</pre></>}
            {mode==='extract'&&extraction&&<><p>{extraction.page_count} páginas procesadas</p><div className="markdown"><Markdown>{extraction.content}</Markdown></div></>}
          </article></section><footer>Tomás Caratti · Felipe Mora — Proyecto académico. Sin OCR.</footer>
      </main>
    }
    createRoot(document.getElementById('root')).render(<App/>);
''')
put("web", "src/style.css", '''
    :root{font-family:Inter,system-ui,sans-serif;color:#202820;background:#f3f1e9;font-synthesis:none}*{box-sizing:border-box}body{margin:0}main{max-width:1250px;margin:auto;padding:45px 28px}header{border-bottom:2px solid #263e34;padding-bottom:24px}.eyebrow{font-size:12px;letter-spacing:2px}h1{font-size:clamp(46px,7vw,82px);letter-spacing:-5px;margin:15px 0}h1 span{color:#a35331}header p{font-size:19px}nav{display:flex;gap:8px;margin-top:24px}button{border:1px solid #bdc4b8;background:#fffef8;border-radius:5px;padding:10px 15px;color:inherit;cursor:pointer;font:inherit}button:hover,button[aria-pressed=true]{background:#263e34;color:white}button:focus-visible,input:focus-visible{outline:3px solid #a35331;outline-offset:3px}button:disabled{opacity:.5;cursor:wait}.workspace{display:grid;grid-template-columns:290px 1fr;border:1px solid #c8cdbf;background:#fffef8;min-height:490px}aside{padding:24px;border-right:1px solid #c8cdbf;background:#e9ecdf}article{padding:30px;min-width:0}h2{font-size:22px}ul{padding:0;list-style:none}li button{width:100%;text-align:left;margin:4px 0;overflow-wrap:anywhere}small{display:block;font-size:12px;overflow-wrap:anywhere;line-height:1.8}form{display:grid;gap:15px;padding:20px 0}form button{justify-self:start;background:#263e34;color:white}input{max-width:100%;padding:16px;border:1px dashed #7f8e78;border-radius:5px}.details{display:flex;justify-content:space-between;align-items:center}.danger{color:#933b28}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:15px/1.7 system-ui;padding-top:20px}.markdown{line-height:1.7;overflow-wrap:anywhere}footer{font-size:12px;margin-top:24px;color:#586452}@media(max-width:700px){main{padding:25px 15px}.workspace{grid-template-columns:1fr}aside{border-right:0;border-bottom:1px solid #c8cdbf}article{padding:20px}h1{letter-spacing:-3px}}
''')
put("web", "vite.config.js", "export default {server:{proxy:{'/documents':'http://localhost:8080','/extract':'http://localhost:8080'}}};\n")
put("web", "Dockerfile", '''
    FROM node:22-bookworm-slim AS build
    WORKDIR /app
    COPY package*.json ./
    RUN npm ci
    COPY . .
    RUN npm run build
    FROM caddy:2-alpine
    COPY --from=build /app/dist /srv
    COPY Caddyfile /etc/caddy/Caddyfile
''')
put("web", "Caddyfile", ":80 {\n root * /srv\n try_files {path} /index.html\n file_server\n}\n")
put("web", ".dockerignore", ".git\nnode_modules\ndist\n.env\n")
put("web", ".github/workflows/ci.yml", '''
    name: CI
    on: [push, pull_request]
    permissions:
      contents: read
    jobs:
      build:
        runs-on: ubuntu-latest
        steps:
          - uses: actions/checkout@v4
          - uses: actions/setup-node@v4
            with:
              node-version: '22'
              cache: npm
          - run: npm ci
          - run: npm run build
          - run: docker build -t web-check .
''')

# Plataforma integradora: clona hermanos a ./repos con un script explícito.
put("platform", ".gitignore", "repos/\nresults/*\n!results/.gitkeep\n.env\n__pycache__/\ntests/stress/pdfs/*.pdf\n")
put("platform", "scripts/setup.ps1", '''
    $ErrorActionPreference = 'Stop'
    $platformRoot = Split-Path $PSScriptRoot -Parent
    $repoRoot = Join-Path $platformRoot 'repos'
    New-Item -ItemType Directory -Force $repoRoot | Out-Null
    foreach ($name in @('extract','ingest','documents','web')) {
        $destination = Join-Path $repoRoot "dds-pdf-$name"
        if (!(Test-Path -LiteralPath $destination)) {
            git clone "https://github.com/TomiCaratti13/dds-pdf-$name.git" $destination
            if ($LASTEXITCODE -ne 0) { throw "No se pudo clonar $name" }
        } else { Write-Output "Existe $destination; se conserva su estado local." }
    }
''')
put("platform", "scripts/setup.sh", '''
    #!/bin/sh
    set -eu
    cd "$(dirname "$0")/.."
    mkdir -p repos
    for name in extract ingest documents web; do
      if [ ! -d "repos/dds-pdf-$name" ]; then
        git clone "https://github.com/TomiCaratti13/dds-pdf-$name.git" "repos/dds-pdf-$name"
      fi
    done
''')
put("platform", "Caddyfile", '''
    :8080 {
        @extract path /extract /health/extract
        handle @extract {
            uri replace /health/extract /health
            reverse_proxy extract:8080
        }
        @write {
            method POST PUT
            path /documents/*
        }
        handle @write {
            reverse_proxy ingest:8000
        }
        @read {
            method GET DELETE
            path /documents/*
        }
        handle @read {
            reverse_proxy documents:8000
        }
        handle /health/ingest {
            rewrite * /health
            reverse_proxy ingest:8000
        }
        handle /health/documents {
            rewrite * /health
            reverse_proxy documents:8000
        }
        handle /internal/* {
            respond "Ruta interna" 404
        }
        handle {
            reverse_proxy web:80
        }
    }
''')
put("platform", "Caddyfile.stress", '''
    :8080 {
        handle /health {
            respond "ok" 200
        }
        handle /extract {
            reverse_proxy {
                dynamic a {
                    name extract
                    port 8080
                    refresh 2s
                    versions ipv4
                }
                lb_policy round_robin
            }
        }
    }
''')
put("platform", "docker-compose.yml", '''
    name: dds-pdf
    services:
      gateway:
        image: caddy:2-alpine
        ports: ["8080:8080"]
        volumes: ["./Caddyfile:/etc/caddy/Caddyfile:ro"]
        depends_on: [ingest, documents, extract, web]
        cpus: '0.5'
        mem_limit: 128m
      extract:
        build: ./repos/dds-pdf-extract
        environment:
          MAX_FILE_SIZE: '12582912'
          MAX_INFLIGHT: '1'
          GOMAXPROCS: '1'
        cpus: '1.0'
        mem_limit: 512m
      ingest:
        build: ./repos/dds-pdf-ingest
        environment:
          EXTRACT_URL: http://extract:8080
          DOCUMENTS_URL: http://documents:8000
          MAX_INFLIGHT: '4'
        cpus: '0.5'
        mem_limit: 256m
      documents:
        build: ./repos/dds-pdf-documents
        environment:
          DB_PATH: /data/documents.json
        volumes: ["documents:/data"]
        cpus: '0.5'
        mem_limit: 256m
      web:
        build: ./repos/dds-pdf-web
        cpus: '0.25'
        mem_limit: 64m
    volumes:
      documents:
''')
put("platform", "docker-compose.stress.yml", '''
    # Independiente: no combinar con el compose completo.
    name: dds-pdf-stress
    services:
      gateway:
        image: caddy:2-alpine
        ports: ["8081:8080"]
        volumes: ["./Caddyfile.stress:/etc/caddy/Caddyfile:ro"]
        depends_on: [extract]
        cpus: '0.5'
        mem_limit: 128m
      extract:
        build: ./repos/dds-pdf-extract
        environment:
          MAX_FILE_SIZE: '12582912'
          MAX_INFLIGHT: '${MAX_INFLIGHT:-1}'
          GOMAXPROCS: '1'
        cpus: '1.0'
        mem_limit: 512m
        deploy:
          replicas: 5
''')
put("platform", "tests/stress/pdfs/.gitkeep", "")
put("platform", "results/.gitkeep", "")
put("platform", "tests/stress/k6-spike.js", '''
    import http from 'k6/http';
    import {check} from 'k6';
    import {SharedArray} from 'k6/data';
    // Copiar los cuatro PDF oficiales con estos nombres y conservar sus hashes en el informe.
    const pdfs = [open('./pdfs/1.pdf','b'),open('./pdfs/2.pdf','b'),open('./pdfs/3.pdf','b'),open('./pdfs/4.pdf','b')];
    export const options={stages:[{duration:'10s',target:100},{duration:'20s',target:100},{duration:'10s',target:0}],thresholds:{http_req_failed:['rate==0']}};
    export default function(){
      const response=http.post((__ENV.BASE_URL||'http://localhost:8081')+'/extract',pdfs[(__VU+__ITER)%4],{headers:{'Content-Type':'application/pdf'},timeout:'30s'});
      check(response,{'HTTP 200':r=>r.status===200,'contrato válido':r=>{try{const b=r.json();return typeof b.content==='string'&&Number.isInteger(b.page_count)}catch{return false}}});
    }
''')
put("platform", "tests/stress/vegeta.sh", '''
    #!/bin/sh
    set -eu
    cd "$(dirname "$0")/../.."
    mkdir -p results
    target="$(mktemp)"
    trap 'rm -f "$target"' EXIT
    for n in 1 2 3 4; do
      printf 'POST %s/extract\\nContent-Type: application/pdf\\n@%s/tests/stress/pdfs/%s.pdf\\n\\n' "${BASE_URL:-http://localhost:8081}" "$(pwd)" "$n" >> "$target"
    done
    vegeta attack -targets="$target" -rate=50/s -duration=30s -timeout=30s > results/vegeta.bin
    vegeta report results/vegeta.bin
    vegeta report -type=json results/vegeta.bin > results/vegeta.json
''')
put("platform", "docs/contracts.md", '''
    # Contratos v1

    ## Extract (stateless)
    `POST /extract`: application/pdf, application/octet-stream o multipart con un
    único `file`. Máximo inicial 12 MiB. Respuesta 200:
    `{"content":"## Página 1\\n\\nTexto", "page_count":1, "text":"Texto"}`.
    content es Markdown básico por página; text preserva texto plano para etapa 1.
    No promete reconstrucción semántica de tablas ni OCR. Error 400/413/415/503;
    saturación devuelve Retry-After. Admisión antes de leer el cuerpo.

    ## Ingest (stateless)
    `POST /documents/upload` y `PUT /documents/{doc_id}`: un PDF en `file`, 5 MiB.
    Extrae vía HTTP y envía JSON a documents. Sin reintentos automáticos de
    escritura: evita repetir una operación de resultado incierto. Timeout 504,
    dependencia caída/contrato inválido 502. Propaga 409 y 503.

    ## Documents (estado local)
    GET `/documents/`, GET/DELETE `/documents/{doc_id}` públicos por gateway.
    POST `/internal/documents`, PUT `/internal/documents/{doc_id}` sólo red interna.
    Entrada JSON: filename, text (plano), checksum SHA-256 hex, size en bytes.
    Respuesta: agrega id UUID, created_at y updated_at. Duplicado 409, ausente 404,
    bloqueo agotado 503. Una réplica de documents, volumen local persistente.

    ## Integración
    Mismo origen de navegador; rutas relativas, sin CORS para la demo integrada.
    El gateway no expone /internal. El frontend renderiza Markdown sin HTML crudo.
    /health informa vida del proceso; no equivale a disponibilidad de dependencias.
''')
put("platform", "docs/informe-tp-carga.md", '''
    # Informe de carga y estrés — plantilla de investigación

    Equipo: Tomás Caratti / Felipe Mora. Estado: resultados pendientes de medir.

    ## Hipótesis
    Medir si MuPDF y el control de admisión mejoran capacidad útil bajo límites.
    No se afirma una mejora sin ejecutar el set oficial.

    ## Reproducibilidad
    Registrar commits de los cinco repos, CPU/RAM del host y Docker, versiones,
    hashes/tamaños/páginas de los cuatro PDF oficiales y comandos exactos.
    Repetir cada configuración al menos tres veces después de calentamiento.
    Separar pruebas con una réplica de las de cinco. No ejecutar otras cargas.

    ## Experimentos pendientes
    1 réplica MAX_INFLIGHT=1; 5 réplicas MAX_INFLIGHT=1; variantes 2 y 4.
    Guardar salida cruda k6/Vegeta, recursos de contenedores y reinicios/OOM.
    Informar 200/s, solicitudes ofrecidas/completadas, errores por código,
    p50/p90/p95/p99 y tiempo máximo. Rechazos 503 no son éxitos.

    ## Comparación con cátedra
    Referencia k6: 25,35 req/s, 0% errores, p95 8,80 s.
    Referencia Vegeta: 50 req/s ofrecidos, 16,65 req/s efectivos,
    66,53% éxito, p50 14,89 s. Exigir mismas restricciones y PDF.

    ## Discusión y conclusión
    Completar después de medir: cuello de botella, cambios descartados,
    calidad del Markdown y límites. No usar el benchmark ASGI de etapa 1 como
    comparación: usa otro transporte y otros documentos.
''')
put("platform", "README.md", '''
    # PDF Lab · Desarrollo de Software 2026

    Proyecto académico UTN San Rafael · Tomás Caratti y Felipe Mora.
    Laboratorio de PDF a Markdown con servicios independientes, biblioteca CRUD
    y un frente web. La base está implementada; la optimización con el set
    oficial y la defensa del TP se completan mediante issues del equipo.

    ## Repositorios
    - [extract](https://github.com/TomiCaratti13/dds-pdf-extract): Go + MuPDF, extracción en memoria, admisión y Markdown.
    - [ingest](https://github.com/TomiCaratti13/dds-pdf-ingest): FastAPI, recepción y orquestación HTTP.
    - [documents](https://github.com/TomiCaratti13/dds-pdf-documents): FastAPI + TinyDB, CRUD y checksum único.
    - [web](https://github.com/TomiCaratti13/dds-pdf-web): React + Vite, biblioteca y laboratorio Markdown.
    - Este repo: gateway Caddy, Compose, contratos, scripts de carga e informe.

    ## Puesta en marcha
    Requiere Git y Docker Desktop con contenedores Linux.
    Clonar este repo y preparar los otros cuatro:
    PowerShell: `powershell -ExecutionPolicy Bypass -File scripts/setup.ps1`
    Linux/macOS: `sh scripts/setup.sh`
    Luego `docker compose up --build` y abrir http://localhost:8080.
    Para detener: `docker compose down`. El volumen de documents conserva datos.

    ## Flujo
    Browser → gateway → ingest → extract → documents.
    GET/DELETE van del gateway a documents; el laboratorio /extract omite la base.
    TinyDB sólo se escala verticalmente en esta base: una réplica con volumen local.
    [Contratos](docs/contracts.md) · [Informe](docs/informe-tp-carga.md).

    ## TP de carga
    Colocar los cuatro PDF oficiales en tests/stress/pdfs/1.pdf a 4.pdf.
    `docker compose -f docker-compose.stress.yml up --build --scale extract=5`
    Publica sólo proxy + extract en http://localhost:8081, sin CRUD/frontend.
    Cada extract: 1 CPU y 512 MiB; máximo cinco réplicas. Proxy: 0,5 CPU/128 MiB.
    k6: `k6 run tests/stress/k6-spike.js --summary-export=results/k6.json`
    Vegeta (shell Linux/WSL): `sh tests/stress/vegeta.sh`.
    Cambiar concurrencia con MAX_INFLIGHT y documentar cada experimento.
    No hay resultados oficiales todavía. No se promete superar a la cátedra.

    ## Trabajo del equipo
    Primero Tomás estabiliza contratos, arranque integrado y baseline.
    Después Tomás optimiza extract/carga y Felipe mejora documents/web.
    Ambos revisan PRs del otro e integran la demo final.
    Cada tarea debe tener aceptación, responsable y evidencia de pruebas.

    ## Alcance
    Markdown básico por páginas, sin OCR ni reconstrucción avanzada de tablas.
    Sin autenticación: entorno académico local. El endpoint interno no sale por
    gateway. go-fitz/MuPDF usa AGPL; revisar su licencia antes de otros usos.
    La entrega de etapa 1 se conserva en su repositorio original.
''')
print("Base generada en", ROOT)
