"""Lógica del Asistente UNE 157001:2014 — portada de engine.js y app.js.

Verificador de completitud, checklist documental y generador de encabezado (4.2).
"""

from __future__ import annotations

from typing import Any

from . import une_data as D


def all_verif_items() -> list[dict[str, Any]]:
    out = []
    for bi, b in enumerate(D.VERIF_BLOQUES):
        for ii, it in enumerate(b["items"]):
            out.append({"id": f"{bi}|{ii}", "bloque": b["bloque"], "item": it})
    return out


def verificar(checked: list[str] | None) -> dict[str, Any]:
    """Calcula completitud total y por bloque, y lista los elementos pendientes."""
    conjunto = set(checked or [])
    bloques = []
    for bi, b in enumerate(D.VERIF_BLOQUES):
        ids = [f"{bi}|{ii}" for ii in range(len(b["items"]))]
        marcados = len([i for i in ids if i in conjunto])
        total = len(b["items"])
        bloques.append({
            "bloque": b["bloque"], "total": total, "marcados": marcados,
            "pct": round(marcados / total * 100) if total else 0,
        })
    items = all_verif_items()
    total = len(items)
    total_marcados = len([x for x in items if x["id"] in conjunto])
    faltantes = [f'{x["bloque"]}: {x["item"]}' for x in items if x["id"] not in conjunto]
    return {
        "bloques": bloques, "total": total, "totalMarcados": total_marcados,
        "pctTotal": round(total_marcados / total * 100) if total else 0,
        "faltantes": faltantes,
    }


def generar_encabezado(campos: dict[str, str]) -> str:
    """Genera el encabezado inicial del proyecto según 4.2."""
    def v(k: str) -> str:
        return (campos.get(k) or "").strip()

    lineas = [v("hTitulo") or "TÍTULO DEL PROYECTO"]
    if v("hCodigo"):
        lineas.append(f"Código o referencia de identificación: {v('hCodigo')}")
    lineas.append("")
    if v("hOrg"):
        lineas.append(f"Organismo u organismos a los que se dirige el proyecto: {v('hOrg')}")
    if v("hProm"):
        lineas.append(f"Promotor: {v('hProm')}" + (f" (DNI/NIF: {v('hPromDni')})" if v("hPromDni") else ""))
    if v("hEmp"):
        lineas.append(f"Emplazamiento: {v('hEmp')}" + (f" — Coordenadas UTM: {v('hUtm')}" if v("hUtm") else ""))
    if v("hEmpOrg"):
        lineas.append(f"Organización encargada de elaborar el proyecto: {v('hEmpOrg')}" + (f" (CIF: {v('hCif')})" if v("hCif") else ""))
    if v("hDirOrg"):
        lineas.append(f"Datos de la organización: {v('hDirOrg')}")
    if v("hProy"):
        s = f"Proyectista: {v('hProy')}"
        if v("hTit"):
            s += f", {v('hTit')}"
        if v("hCol"):
            s += f" — {v('hCol')}"
        if v("hProyDni"):
            s += f" (DNI/NIF: {v('hProyDni')})"
        lineas.append(s)
    if v("hDomProy"):
        lineas.append(f"Domicilio profesional del proyectista: {v('hDomProy')}")
    return "\n".join(lineas)


def datos_completos() -> dict[str, Any]:
    """Todo el contenido de la norma para renderizar en el cliente."""
    return {
        "DOCUMENTOS": D.DOCUMENTOS, "REQ_GEN": D.REQ_GEN, "INFO_INI": D.INFO_INI,
        "MEMORIA_CAPS": D.MEMORIA_CAPS, "ANEXOS_ITEMS": D.ANEXOS_ITEMS,
        "PLANOS_ITEMS": D.PLANOS_ITEMS, "PLIEGO_ITEMS": D.PLIEGO_ITEMS,
        "MEDICIONES_ITEMS": D.MEDICIONES_ITEMS, "PRESUPUESTO_ITEMS": D.PRESUPUESTO_ITEMS,
        "NORMAS_CONSULTA": D.NORMAS_CONSULTA, "DEFINICIONES": D.DEFINICIONES,
        "VERIF_BLOQUES": D.VERIF_BLOQUES, "DOC_GRUPOS": D.DOC_GRUPOS,
        "NORMAS": D.NORMAS,
    }
