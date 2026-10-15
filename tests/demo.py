"""Demostración HTTP de etapa 1 con Uvicorn y base aislada.

Ejecutar: uv run --frozen python -m tests.demo
Preparar archivos para Swagger: uv run --frozen python -m tests.demo --samples DIR
"""

import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic, sleep

import httpx

from tests.pdf_factory import pdf_with_text


LIMIT = 5 * 1024 * 1024


def samples() -> dict[str, bytes]:
    return {
        "original.pdf": pdf_with_text("Etapa 1 - primera pagina", "Segunda pagina"),
        "reemplazo.pdf": pdf_with_text("Documento actualizado"),
        "invalido.pdf": b"Esto no es un PDF.",
        "excedido.pdf": pdf_with_text("Demasiado grande", padding=LIMIT),
    }


@contextmanager
def server(folder: Path):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    env = {**os.environ, "DB_PATH": str(folder / "demo.json"),
           "MAX_FILE_SIZE": str(LIMIT), "DB_LOCK_TIMEOUT": "10"}
    with (folder / "server.log").open("w", encoding="utf-8") as log:
        process = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1",
             "--port", str(port)],
            cwd=Path(__file__).resolve().parents[1], env=env,
            stdout=log, stderr=subprocess.STDOUT,
        )
        try:
            with httpx.Client(base_url=f"http://127.0.0.1:{port}", timeout=15,
                              trust_env=False) as client:
                deadline = monotonic() + 15
                while monotonic() < deadline and process.poll() is None:
                    try:
                        if client.get("/health").status_code == 200:
                            break
                    except httpx.TransportError:
                        pass
                    sleep(0.05)
                else:
                    raise RuntimeError((folder / "server.log").read_text(encoding="utf-8"))
                yield client
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()


def demonstrate() -> list[dict]:
    results = []

    def expect(response, status, step):
        if response.status_code != status:
            raise AssertionError(f"{step}: {response.status_code}, {response.text}")
        results.append({"paso": step, "status": response.status_code})
        return response

    files = samples()
    with TemporaryDirectory(prefix="etapa1-demo-") as directory:
        folder = Path(directory)
        with server(folder) as client:
            expect(client.get("/docs"), 200, "Swagger disponible")
            schema = expect(client.get("/openapi.json"), 200, "Contrato OpenAPI").json()
            for path, method in [("/documents/upload", "post"), ("/documents/{doc_id}", "put")]:
                body = schema["paths"][path][method]["requestBody"]
                assert body["content"]["multipart/form-data"]["schema"]["properties"]["file"]["format"] == "binary"
            created = expect(client.post("/documents/upload", files={
                "file": ("original.pdf", files["original.pdf"], "application/pdf")
            }), 201, "Crear PDF de dos páginas").json()
            assert created["text"] == "Etapa 1 - primera pagina\nSegunda pagina"
            assert created["checksum"] == hashlib.sha256(files["original.pdf"]).hexdigest()
            doc_id = created["id"]
            assert len(expect(client.get("/documents/"), 200, "Listar").json()) == 1
            expect(client.get(f"/documents/{doc_id}"), 200, "Consultar por ID")
            expect(client.post("/documents/upload", files={
                "file": ("otro-nombre.pdf", files["original.pdf"])
            }), 409, "Rechazar duplicado con otro nombre")
            for name, status in [("invalido.pdf", 400), ("excedido.pdf", 413)]:
                expect(client.post("/documents/upload", files={"file": (name, files[name])}),
                       status, f"Rechazar {name}")
            updated = expect(client.put(f"/documents/{doc_id}", files={
                "file": ("reemplazo.pdf", files["reemplazo.pdf"])
            }), 200, "Reemplazar PDF").json()
            assert updated["id"] == doc_id and updated["created_at"] == created["created_at"]
            assert updated["updated_at"] and updated["text"] == "Documento actualizado"
            assert updated["checksum"] == hashlib.sha256(files["reemplazo.pdf"]).hexdigest()
        # Un proceso nuevo debe leer el contenido persistido, sin caché del anterior.
        with server(folder) as client:
            persisted = expect(client.get(f"/documents/{doc_id}"), 200,
                               "Consultar después de reiniciar Uvicorn").json()
            assert persisted == updated
            expect(client.delete(f"/documents/{doc_id}"), 204, "Eliminar")
            expect(client.get(f"/documents/{doc_id}"), 404, "Confirmar eliminación")
            assert expect(client.get("/documents/"), 200, "Confirmar colección vacía").json() == []
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples", type=Path, help="Crear muestras del cliente para probar /docs")
    args = parser.parse_args()
    if args.samples:
        args.samples.mkdir(parents=True, exist_ok=True)
        for filename, content in samples().items():
            target = args.samples / filename
            # No reemplazar archivos existentes del usuario.
            with target.open("xb") as output:
                output.write(content)
            print(target.resolve())
    else:
        print(json.dumps(demonstrate(), ensure_ascii=False, indent=2))
