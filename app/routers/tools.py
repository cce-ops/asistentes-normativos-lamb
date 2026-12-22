"""Asistentes normativos y documentales (LAMB) — rutas demo y LTI.

Bloque 2 de la consolidación. Agrupa en una sola app sobre
`lamb-tool-template`:

  - Asistente REBT (RD 842/2002, ITC-BT-01 a BT-52)
  - Asistente PACA (Ley 20/2009)
  - Asistente UNE 157001:2014
  - Archivo → Markdown (MarkItDown)

Páginas LTI (protegidas por sesión):
  - /tools                    → selector de herramienta
  - /tools/rebt               → Asistente REBT
  - /tools/paca               → Asistente PACA
  - /tools/une                → Asistente UNE 157001:2014
  - /tools/convertidor        → Archivo → Markdown

Páginas demo (pruebas locales sin LMS):
  - /demo, /demo/rebt, /demo/paca, /demo/une, /demo/convertidor

API (mismas rutas bajo /demo/<herramienta>/... y /tools/<herramienta>/...):
  - REBT:        datos, cargas, proteccion, doc, ve, seccion, admisible, tierra
  - PACA:        datos, actividades, clasificar, anexos
  - UNE:         datos, verificador (GET/POST), checklist (GET/POST), encabezado
  - Convertidor: config, convertir (multipart), descargar
"""

from __future__ import annotations

from fastapi import APIRouter, File, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.templating import Jinja2Templates

from .. import sessions
from .. import db
from ..tools import converter as conv
from ..tools import paca_logic as P
from ..tools import rebt_data as D
from ..tools import rebt_engine as E
from ..tools import une_logic as U

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


def _ctx(request: Request, demo: bool = False, current: str | None = None) -> dict:
    if demo:
        token, is_instructor = "demo", True
        consumer_guid = ""
        resource_link_id = ""
    else:
        session = sessions.resolve_session(request)
        token = session["token"]
        is_instructor = bool(session["is_instructor"])
        consumer_guid = session["consumer_guid"]
        resource_link_id = session["resource_link_id"]
    return {
        "session_token": token,
        "is_instructor": is_instructor,
        "current": current,
        "consumer_guid": consumer_guid,
        "resource_link_id": resource_link_id,
    }


def _visible_tools(ctx: dict) -> list[dict]:
    """Devuelve la lista de herramientas filtrada por visibilidad para el alumnado."""
    tools = db.bloque2_tool_list()
    visible = []
    for t in tools:
        vis = db.is_tool_visible_for_students(
            t["tool_id"], "", ctx["consumer_guid"], ctx["resource_link_id"]
        )
        if ctx["is_instructor"] or vis:
            t["visible_for_students"] = vis
            visible.append(t)
    return visible


def _check_tool_visible(request: Request, tool_id: str):
    """Si el usuario es alumno y la herramienta no es visible, lanza 403."""
    ctx = _ctx(request)
    if ctx["is_instructor"]:
        return
    if not db.is_tool_visible_for_students(
        tool_id, "", ctx["consumer_guid"], ctx["resource_link_id"]
    ):
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="Esta herramienta está oculta para el alumnado.")


# ===========================================================================
# SELECTOR
# ===========================================================================

@router.get("/tools", response_class=HTMLResponse)
def tools_selector(request: Request):
    ctx = _ctx(request, False)
    ctx["tools"] = _visible_tools(ctx)
    return templates.TemplateResponse(request, "tools_selector.html", ctx)


@router.get("/demo", response_class=HTMLResponse)
def demo_selector(request: Request):
    ctx = _ctx(request, True)
    ctx["tools"] = _visible_tools(ctx)
    return templates.TemplateResponse(request, "tools_selector.html", ctx)


# ===========================================================================
# REBT — páginas
# ===========================================================================

@router.get("/demo/rebt", response_class=HTMLResponse)
def rebt_demo_page(request: Request):
    return templates.TemplateResponse(request, "rebt.html", _ctx(request, True, "rebt"))


@router.get("/tools/rebt", response_class=HTMLResponse)
def rebt_tools_page(request: Request):
    _check_tool_visible(request, "rebt")
    return templates.TemplateResponse(request, "rebt.html", _ctx(request, False, "rebt"))


# ===========================================================================
# REBT — API
# ===========================================================================

def _rebt_datos() -> dict:
    return {
        "ok": True, "itcs": D.ITCS, "tablas": D.TABLAS,
        "normas": D.NORMAS, "normasUne": D.NORMAS_UNE,
        "docGrupos": D.DOC_GRUPOS, "bt04": D.BT04_GRUPOS,
        "bt52t1": D.BT52_TABLA1, "bt52t2": D.BT52_TABLA2,
        "bt27": D.BT27_VOLUMENES,
    }


@router.get("/demo/rebt/datos")
def rebt_demo_datos():
    return JSONResponse(_rebt_datos())


@router.get("/tools/rebt/datos")
def rebt_tools_datos(request: Request):
    sessions.resolve_session(request)
    return JSONResponse(_rebt_datos())


@router.post("/demo/rebt/cargas")
async def rebt_demo_cargas(request: Request):
    return JSONResponse(E.cargas_calc(await request.json()))


@router.post("/tools/rebt/cargas")
async def rebt_tools_cargas(request: Request):
    sessions.resolve_session(request)
    return JSONResponse(E.cargas_calc(await request.json()))


@router.post("/demo/rebt/proteccion")
async def rebt_demo_proteccion(request: Request):
    return JSONResponse(E.proteccion_calc(await request.json()))


@router.post("/tools/rebt/proteccion")
async def rebt_tools_proteccion(request: Request):
    sessions.resolve_session(request)
    return JSONResponse(E.proteccion_calc(await request.json()))


@router.post("/demo/rebt/doc")
async def rebt_demo_doc(request: Request):
    return JSONResponse(E.doc_calc(await request.json()))


@router.post("/tools/rebt/doc")
async def rebt_tools_doc(request: Request):
    sessions.resolve_session(request)
    return JSONResponse(E.doc_calc(await request.json()))


@router.post("/demo/rebt/ve")
async def rebt_demo_ve(request: Request):
    return JSONResponse(E.ve_calc(await request.json()))


@router.post("/tools/rebt/ve")
async def rebt_tools_ve(request: Request):
    sessions.resolve_session(request)
    return JSONResponse(E.ve_calc(await request.json()))


@router.post("/demo/rebt/seccion")
async def rebt_demo_seccion(request: Request):
    return JSONResponse(E.seccion_cable_calc(await request.json()))


@router.post("/tools/rebt/seccion")
async def rebt_tools_seccion(request: Request):
    sessions.resolve_session(request)
    return JSONResponse(E.seccion_cable_calc(await request.json()))


@router.post("/demo/rebt/admisible")
async def rebt_demo_admisible(request: Request):
    return JSONResponse(E.admisible_section_calc(await request.json()))


@router.post("/tools/rebt/admisible")
async def rebt_tools_admisible(request: Request):
    sessions.resolve_session(request)
    return JSONResponse(E.admisible_section_calc(await request.json()))


@router.post("/demo/rebt/tierra")
async def rebt_demo_tierra(request: Request):
    return JSONResponse(E.resistencia_tierra_calc(await request.json()))


@router.post("/tools/rebt/tierra")
async def rebt_tools_tierra(request: Request):
    sessions.resolve_session(request)
    return JSONResponse(E.resistencia_tierra_calc(await request.json()))


# ===========================================================================
# PACA — páginas
# ===========================================================================

@router.get("/demo/paca", response_class=HTMLResponse)
def paca_demo_page(request: Request):
    return templates.TemplateResponse(request, "paca.html", _ctx(request, True, "paca"))


@router.get("/tools/paca", response_class=HTMLResponse)
def paca_tools_page(request: Request):
    _check_tool_visible(request, "paca")
    return templates.TemplateResponse(request, "paca.html", _ctx(request, False, "paca"))


# ===========================================================================
# PACA — API
# ===========================================================================

@router.get("/demo/paca/datos")
def paca_demo_datos():
    return JSONResponse({"ok": True, **P.datos()})


@router.get("/tools/paca/datos")
def paca_tools_datos(request: Request):
    sessions.resolve_session(request)
    return JSONResponse({"ok": True, **P.datos()})


def _paca_actividades(sector: str, q: str) -> dict:
    return {"items": P.buscar_actividades(sector, q)}


@router.get("/demo/paca/actividades")
def paca_demo_actividades(sector: str = "", q: str = ""):
    return JSONResponse(_paca_actividades(sector, q))


@router.get("/tools/paca/actividades")
def paca_tools_actividades(request: Request, sector: str = "", q: str = ""):
    sessions.resolve_session(request)
    return JSONResponse(_paca_actividades(sector, q))


def _paca_clasificar(annex: str, code: str):
    a = P.find_actividad(annex, code)
    if not a:
        return JSONResponse({"error": "Actividad no encontrada."}, status_code=404)
    return JSONResponse({"ok": True, **P.resultado(a)})


@router.get("/demo/paca/clasificar")
def paca_demo_clasificar(annex: str = "", code: str = ""):
    return _paca_clasificar(annex, code)


@router.get("/tools/paca/clasificar")
def paca_tools_clasificar(request: Request, annex: str = "", code: str = ""):
    sessions.resolve_session(request)
    return _paca_clasificar(annex, code)


def _paca_anexos(q: str, annex: str, regime: str) -> dict:
    items = P.filtrar_anexos(q, annex, regime)
    return {"items": items[:300], "total": len(items)}


@router.get("/demo/paca/anexos")
def paca_demo_anexos(q: str = "", annex: str = "", regime: str = ""):
    return JSONResponse(_paca_anexos(q, annex, regime))


@router.get("/tools/paca/anexos")
def paca_tools_anexos(request: Request, q: str = "", annex: str = "", regime: str = ""):
    sessions.resolve_session(request)
    return JSONResponse(_paca_anexos(q, annex, regime))


# ===========================================================================
# UNE 157001:2014 — páginas
# ===========================================================================

@router.get("/demo/une", response_class=HTMLResponse)
def une_demo_page(request: Request):
    return templates.TemplateResponse(request, "une.html", _ctx(request, True, "une"))


@router.get("/tools/une", response_class=HTMLResponse)
def une_tools_page(request: Request):
    _check_tool_visible(request, "une")
    return templates.TemplateResponse(request, "une.html", _ctx(request, False, "une"))


# ===========================================================================
# UNE 157001:2014 — API
# ===========================================================================

# Estado en memoria por token de sesión (demo o LTI): verificador y checklist.
_SESSIONS: dict[str, dict] = {}


def _une_state(token: str) -> dict:
    if token not in _SESSIONS:
        _SESSIONS[token] = {"verif": [], "docs": []}
    return _SESSIONS[token]


@router.get("/demo/une/datos")
def une_demo_datos():
    return JSONResponse({"ok": True, **U.datos_completos()})


@router.get("/tools/une/datos")
def une_tools_datos(request: Request):
    sessions.resolve_session(request)
    return JSONResponse({"ok": True, **U.datos_completos()})


@router.get("/demo/une/verificador")
def une_demo_verificador():
    st = _une_state("demo")
    return JSONResponse({"checked": st["verif"], "resultado": U.verificar(st["verif"])})


@router.post("/demo/une/verificador")
async def une_demo_verificador_guardar(request: Request):
    b = await request.json()
    st = _une_state("demo")
    st["verif"] = b.get("checked", [])
    return JSONResponse({"ok": True, "resultado": U.verificar(st["verif"])})


@router.get("/tools/une/verificador")
def une_tools_verificador(request: Request):
    token = sessions.resolve_session(request)["token"]
    st = _une_state(token)
    return JSONResponse({"checked": st["verif"], "resultado": U.verificar(st["verif"])})


@router.post("/tools/une/verificador")
async def une_tools_verificador_guardar(request: Request):
    token = sessions.resolve_session(request)["token"]
    b = await request.json()
    st = _une_state(token)
    st["verif"] = b.get("checked", [])
    return JSONResponse({"ok": True, "resultado": U.verificar(st["verif"])})


@router.get("/demo/une/checklist")
def une_demo_checklist():
    st = _une_state("demo")
    return JSONResponse({"checked": st["docs"]})


@router.post("/demo/une/checklist")
async def une_demo_checklist_guardar(request: Request):
    b = await request.json()
    st = _une_state("demo")
    st["docs"] = b.get("checked", [])
    return JSONResponse({"ok": True})


@router.get("/tools/une/checklist")
def une_tools_checklist(request: Request):
    token = sessions.resolve_session(request)["token"]
    st = _une_state(token)
    return JSONResponse({"checked": st["docs"]})


@router.post("/tools/une/checklist")
async def une_tools_checklist_guardar(request: Request):
    token = sessions.resolve_session(request)["token"]
    b = await request.json()
    st = _une_state(token)
    st["docs"] = b.get("checked", [])
    return JSONResponse({"ok": True})


def _une_encabezado(b: dict) -> dict:
    return {"texto": U.generar_encabezado(b)}


@router.post("/demo/une/encabezado")
async def une_demo_encabezado(request: Request):
    return JSONResponse(_une_encabezado(await request.json()))


@router.post("/tools/une/encabezado")
async def une_tools_encabezado(request: Request):
    sessions.resolve_session(request)
    return JSONResponse(_une_encabezado(await request.json()))


# ===========================================================================
# ARCHIVO → MARKDOWN — páginas
# ===========================================================================

@router.get("/demo/convertidor", response_class=HTMLResponse)
def convertidor_demo_page(request: Request):
    return templates.TemplateResponse(request, "convertidor.html", _ctx(request, True, "convertidor"))


@router.get("/tools/convertidor", response_class=HTMLResponse)
def convertidor_tools_page(request: Request):
    _check_tool_visible(request, "convertidor")
    return templates.TemplateResponse(request, "convertidor.html", _ctx(request, False, "convertidor"))


# ===========================================================================
# ARCHIVO → MARKDOWN — API
# ===========================================================================

def _conv_config() -> dict:
    return {
        "supported": conv.SUPPORTED,
        "maxMB": conv.MAX_MB,
        "maxPreview": conv.MAX_PREVIEW_CHARS,
    }


@router.get("/demo/convertidor/config")
def convertidor_demo_config():
    return JSONResponse(_conv_config())


@router.get("/tools/convertidor/config")
def convertidor_tools_config(request: Request):
    sessions.resolve_session(request)
    return JSONResponse(_conv_config())


async def _convertir_archivo(file: UploadFile):
    try:
        data = await file.read()
        r = conv.convertir(file.filename or "documento", data)
        return JSONResponse({"ok": True, **r})
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=400)


@router.post("/demo/convertidor/convertir")
async def convertidor_demo_convertir(request: Request, file: UploadFile = File(...)):
    return await _convertir_archivo(file)


@router.post("/tools/convertidor/convertir")
async def convertidor_tools_convertir(request: Request, file: UploadFile = File(...)):
    sessions.resolve_session(request)
    return await _convertir_archivo(file)


def _descargar_markdown(b: dict) -> Response:
    texto = b.get("text", "")
    nombre = b.get("nombre") or "documento.md"
    return Response(
        texto.encode("utf-8"),
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{nombre}"'},
    )


@router.post("/demo/convertidor/descargar")
async def convertidor_demo_descargar(request: Request):
    return _descargar_markdown(await request.json())


@router.post("/tools/convertidor/descargar")
async def convertidor_tools_descargar(request: Request):
    sessions.resolve_session(request)
    return _descargar_markdown(await request.json())
