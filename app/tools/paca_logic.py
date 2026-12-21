"""Lógica del Asistente PACA — portada de app.js."""

from __future__ import annotations

from typing import Any

from .paca_data import ACTIVITIES

REGIME_CLASS = {
    "Autorización ambiental": "aut",
    "Licencia ambiental": "lic",
    "Comunicación ambiental": "com",
    "Declaración de impacto ambiental con autorización sustantiva": "dia",
}


def regime_class(r: str) -> str:
    return REGIME_CLASS.get(r, "com")


def sectores() -> list[str]:
    return sorted({a["sector"] for a in ACTIVITIES if a.get("sector")})


def actividad_label(a: dict[str, Any]) -> str:
    texto = a["text"]
    short = texto[:95] + "…" if len(texto) > 95 else texto
    return f'{a["code"]} — {short} ({a["annex"]})'


def buscar_actividades(sector: str = "", q: str = "") -> list[dict[str, Any]]:
    """Filtra por sector y texto/código; devuelve las actividades."""
    q = (q or "").lower().strip()
    out = []
    for a in ACTIVITIES:
        if sector and a.get("sector") != sector:
            continue
        if q:
            hay = " ".join([a["code"], a["text"], a["annex"], a.get("sector", "")]).lower()
            if q not in hay:
                continue
        out.append(a)
    return out


def find_actividad(annex: str, code: str) -> dict[str, Any] | None:
    for a in ACTIVITIES:
        if a["annex"] == annex and a["code"] == code:
            return a
    return None


def docs_for_regime(regime: str) -> list[str]:
    """Documentación mínima requerida según el régimen de intervención."""
    mapa = {
        "Autorización ambiental": [
            "Solicitud de autorización ambiental",
            "Estudio de impacto ambiental (art. 18), firmado por técnico competente",
            "Proyecto básico (descripción detallada y alcance de la actividad e instalaciones)",
            "Documentación sobre accidentes graves (si aplica)",
            "Informe urbanístico del ayuntamiento (compatibilidad urbanística y servicios)",
            "Características del suelo (si la actividad es potencialmente contaminante del suelo)",
            "Designación del técnico responsable de la ejecución del proyecto",
            "Declaración de datos confidenciales (si procede)",
            "Documentación sectorial adicional exigible",
        ],
        "Licencia ambiental": [
            "Solicitud de licencia ambiental",
            "Proyecto básico con estudio ambiental (contenido art. 18 a, c, d, f, g)",
            "Características del suelo (si la actividad es potencialmente contaminante)",
            "Designación del técnico responsable de ejecutar el proyecto",
            "Declaración de datos confidenciales (si procede)",
            "Informe del departamento competente en seguridad industrial (si hay sustancias tóxicas/muy tóxicas)",
            "Documentación sectorial adicional exigible",
        ],
        "Comunicación ambiental": [
            "Comunicación ambiental (declaración responsable)",
            "Proyecto básico con memoria ambiental (o solo memoria ambiental si así se determina)",
            "Certificación del técnico competente (adecuación al estudio ambiental y proyecto)",
            "Certificación de entidad colaboradora o servicios técnicos municipales (si se requieren mediciones)",
            "Autorización de vertidos (si la actividad incluye vertido de aguas residuales)",
            "Títulos administrativos habilitantes o controles iniciales sectoriales",
        ],
    }
    return mapa.get(regime, [])


def resultado(a: dict[str, Any]) -> dict[str, Any]:
    """Prepara el resultado del clasificador para la UI."""
    return {
        "regime": a["regime"], "cls": regime_class(a["regime"]),
        "code": a["code"], "text": a["text"], "annex": a["annex"],
        "sector": a.get("sector", ""), "authority": a.get("authority", ""),
        "control": a.get("control", ""),
        "docs": docs_for_regime(a["regime"]),
    }


def filtrar_anexos(q: str = "", annex: str = "", regime: str = "") -> list[dict[str, Any]]:
    """Búsqueda en el explorador de anexos."""
    q = (q or "").lower().strip()
    out = []
    for a in ACTIVITIES:
        if annex and a["annex"] != annex:
            continue
        if regime and a["regime"] != regime:
            continue
        if q:
            hay = " ".join([a["code"], a["text"], a["annex"], a.get("sector", ""), a["regime"]]).lower()
            if q not in hay:
                continue
        out.append(a)
    return out


def datos() -> dict[str, Any]:
    return {
        "actividades": ACTIVITIES,
        "sectores": sectores(),
        "regimenes": sorted({a["regime"] for a in ACTIVITIES}),
        "anexos": sorted({a["annex"] for a in ACTIVITIES}),
        "total": len(ACTIVITIES),
    }
