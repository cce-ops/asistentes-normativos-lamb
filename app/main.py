"""asistentes-normativos-lamb — asistentes normativos y documentales conectados a LAMB por LTI 1.1.

Bloque 2 de la consolidación. Agrupa en una sola app sobre la plantilla LAMB:
  - Asistente REBT (RD 842/2002, ITC-BT-01 a BT-52)
  - Asistente PACA (Ley 20/2009)
  - Asistente UNE 157001:2014
  - Archivo → Markdown (MarkItDown)

Punto de entrada FastAPI. Monta:
  - LTI launch + validación OAuth
  - Chat de estudiante (streaming desde LAMB)
  - Setup y dashboard de profesorado (roster, notas, passback al LMS)
  - Consola de administración (/admin)
  - Las cuatro herramientas (selector /tools y páginas /tools/...)

Arranque:
    uvicorn app.main:app --host 0.0.0.0 --port 8080
"""

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from . import db, settings_store
from .routers import admin, api, chat, instructor, lti_launch, tools

app = FastAPI(title="Asistentes Normativos y Documentales (LAMB)", docs_url=None, redoc_url=None)


@app.on_event("startup")
def _startup() -> None:
    db.init_db()
    settings_store.seed_from_env()


@app.get("/healthz")
def healthz() -> JSONResponse:
    return JSONResponse({"status": "ok"})


app.include_router(admin.router)
app.include_router(lti_launch.router)
app.include_router(chat.router)
app.include_router(instructor.router)
app.include_router(tools.router)
app.include_router(api.router)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

templates = Jinja2Templates(directory="app/templates")
