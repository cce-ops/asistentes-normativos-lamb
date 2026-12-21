"""Motor de cálculo REBT — portado de engine.js."""

from __future__ import annotations

import math
from typing import Any

from . import rebt_data as D

SQRT3 = math.sqrt(3)


def fmt(n, dec: int = 0) -> str:
    if n is None or n == "" or (isinstance(n, float) and math.isnan(n)):
        return "—"
    return f"{float(n):,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


# ---------- BT-10 ----------

def simultaneidad(n: int, nocturna: bool) -> float:
    if nocturna:
        return n
    if n <= 21:
        return D.TABLA_SIMULT.get(n, 15.3)
    return 15.3 + (n - 21) * 0.5


def carga_locales(m2: float) -> float:
    return max(100 * m2, 3450) if m2 > 0 else 0


def carga_garaje(m2: float, forzada: bool) -> float:
    return max((20 if forzada else 10) * m2, 3450) if m2 > 0 else 0


def carga_ve(plazas: int, pot_unit: float = 3680, spl: bool = False) -> dict[str, Any]:
    if not plazas or plazas <= 0:
        return {"bruto": 0, "aplicada": 0, "factor": 1}
    bruto = 3680 * (0.10 * plazas)
    factor = 0.3 if spl else 1.0
    return {"bruto": bruto, "aplicada": bruto * factor, "factor": factor}


IGA_GAMA = [25, 32, 40, 50, 63, 80, 100, 125, 160, 200, 250, 315, 400, 500, 630, 800, 1000]


def cargas_calc(d: dict[str, Any]) -> dict[str, Any]:
    n = int(d.get("nViv") or 0)
    if n < 1:
        return {"error": "Introduce al menos una vivienda."}

    pot_viv = float(d.get("potViv") or 0)
    nocturna = bool(d.get("tarifaNoct"))
    coef = simultaneidad(n, nocturna)
    pv = pot_viv * coef
    psg = float(d.get("servGen") or 0)
    pcl = carga_locales(float(d.get("locCom") or 0))
    pg = carga_garaje(float(d.get("garaje") or 0), d.get("garTipo") == "forzada")
    ve = carga_ve(int(d.get("plazasVE") or 0), float(d.get("potVE") or 3680), bool(d.get("conSPL")))
    total = pv + psg + pcl + pg + ve["aplicada"]

    componentes = [
        ["Viviendas", f"{fmt(pv)} W", f"{fmt(n)} viviendas × {fmt(pot_viv)} W × coef. {fmt(coef,1)}"],
        ["Servicios generales", f"{fmt(psg)} W", "Sin factor de reducción (BT-10.3.2)"],
        ["Locales comerciales / oficinas", f"{fmt(pcl)} W", "Mín. 100 W/m² y 3.450 W; simultaneidad 1"],
        ["Garaje", f"{fmt(pg)} W", f'{"20" if d.get("garTipo")=="forzada" else "10"} W/m²; mín. 3.450 W; simultaneidad 1'],
        ["Recarga VE", f'{fmt(ve["aplicada"])} W',
         f'3.680 W × 10 % plazas = {fmt(ve["bruto"])} W × factor {ve["factor"]}' if ve["bruto"] else "Sin plazas previstas"],
    ]

    mono = d.get("suministro") == "mono"
    u = 230 if mono else 400
    i = total / 230 if mono else total / (SQRT3 * 400)

    icp = next((v for v in D.ICP_GAMA if v >= i), None)
    icp_txt = (f"{icp} A" if icp is not None and i <= 63 else
               ("> 63 A: sin ICP; intensidad regulable, maxímetro o integrador" if i > 63 else "—"))
    iga = next((v for v in IGA_GAMA if v >= i), None)
    nc = int(d.get("nCircuitos") or 0)
    diferenciales = max(1, math.ceil(nc / 5)) if nc > 0 else 1

    notas = [
        f"Intensidad de diseño I = {fmt(i,1)} A a {u} V (monofásico: I = P/230; trifásico: I = P/(√3·400)).",
        "El IGA ha de tener poder de corte suficiente, 4.500 A como mínimo (BT-17.3), y ser independiente del ICP.",
        f"Diferenciales: uno de 30 mA por cada 5 circuitos (BT-25.2.3) → {diferenciales} ud(s) para {nc} circuitos; intensidad asignada ≥ IGA.",
        "C13 con diferencial exclusivo de clase A según BT-52.",
        "Caída de tensión máxima: 3 % en viviendas; 3 % alumbrado / 5 % resto de usos; 5 % en recarga VE (BT-19.2.2.2 y BT-52).",
    ]
    if d.get("electAlta"):
        notas.append("Electrificación elevada: la potencia a prever por vivienda no será inferior a 9.200 W (BT-10.2.1.2).")
    if d.get("esquema") == "TN-C":
        notas.append("Esquema TN-C: no se usarán dispositivos de protección diferencial-residual (BT-24.4.1.1).")
    if d.get("esquema") == "TN-C-S":
        notas.append("TN-C-S: no se usa conductor CPN aguas abajo del diferencial; conexión a tierra del conductor de protección aguas arriba del diferencial (BT-24.4.1.1).")

    return {"componentes": componentes, "total": total, "intensidad": i, "tension": u,
            "icp": icp_txt, "iga": f"{iga} A (mínimo 25 A)" if iga is not None else "—",
            "diferenciales": diferenciales, "notas": notas}


# ---------- BT-24 ----------

def proteccion_calc(d: dict[str, Any]) -> dict[str, Any]:
    u0 = float(d.get("U0") or 0)
    z = float(d.get("Zs") or 0)
    ia = float(d.get("Ia") or 0)
    if not u0 or not z or not ia:
        return {"error": "Introduce U0, la impedancia y la corriente que asegura el corte."}
    esquema = d.get("esquema", "TN")
    if esquema == "TN":
        producto, limite, formula, cumple = z * ia, u0, "Zs × Ia ≤ U0", z * ia <= u0
    elif esquema == "TT":
        producto, limite, formula, cumple = z * ia, u0, "RA × Ia ≤ U (50 V; 24 V en local conductor)", z * ia <= u0
    else:  # IT
        if d.get("neutro") == "no":
            u = SQRT3 * u0
            producto, limite, formula, cumple = 2 * z * ia, u, "2 × Zs × Ia ≤ U (tensión entre fases)", 2 * z * ia <= u
        else:
            producto, limite, formula, cumple = 2 * z * ia, u0, "2 × Zs′ × Ia ≤ U0 (neutro distribuido)", 2 * z * ia <= u0
    tiempo = "0,4 s" if u0 <= 230 else ("0,2 s" if u0 <= 400 else "0,1 s")
    return {"esquema": esquema, "formula": formula, "producto": producto, "limite": limite,
            "cumple": cumple, "tiempo": tiempo, "U0": u0,
            "detalle": f"{fmt(producto,3)} ≤ {fmt(limite,1)} → " +
                       ("CUMPLE" if cumple else "NO CUMPLE: reduce Zs/RA (más sección, más corto el circuito o diferencial)")}


# ---------- BT-04 ----------

def doc_calc(d: dict[str, Any]) -> dict[str, Any]:
    g = next((x for x in D.BT04_GRUPOS if x[0] == d.get("grupo")), None)
    if not g:
        return {"error": "Selecciona un grupo de instalación."}
    p = float(d.get("pot") or 0)
    limite_txt = g[2]
    necesario = False
    grupo = g[0]
    if grupo in ("g", "h", "i", "j", "l", "m"):
        necesario = True
    elif grupo == "z":
        if d.get("modo4"):
            necesario = True; limite_txt = "Sin límite: incluye estaciones en modo de carga 4"
        elif d.get("exterior") and p > 10000:
            necesario = True; limite_txt = "En exterior: P > 10 kW"
        else:
            necesario = p > 50000
    else:
        import re
        nums = re.findall(r"\d+", g[2].replace(".", ""))
        lim = int(nums[0]) if nums else 0
        necesario = p > lim
    return {"grupo": grupo, "tipo": g[1], "limite": limite_txt, "P": p, "necesita": necesario}


# ---------- BT-52 ----------

def ve_calc(d: dict[str, Any]) -> dict[str, Any]:
    uni = d.get("caso") == "uni"
    tabla = D.BT52_TABLA1 if uni else D.BT52_TABLA2
    key = d.get("inUni") if uni else d.get("inCole")
    fila = next((r for r in tabla if str(r[1]).startswith(str(key) + " ")), None)
    if not fila:
        return {"error": "Escalón no encontrado."}
    notas = (["Circuito C13 según BT-25; monofásico ≤ 9.200 W para evitar desequilibrios.",
              "Potencia prevista por toma, tipo de base e interruptor: según BT-52; el proyectista puede justificar otra potencia."]
             if uni else
             ["Estaciones monofásicas repartidas equilibradamente entre las tres fases.",
              "Número máximo calculado para estaciones de 3.680 W unitarias; justificable otro número con distinta potencia unitaria."])
    return {"caso": "Vivienda unifamiliar (tabla 1)" if uni else "Colectivo trifásico (tabla 2)", "fila": fila, "notas": notas}


# ---------- BT-19 ----------

SECCIONES = [1.5, 2.5, 4, 6, 10, 16, 25, 35, 50, 70, 95, 120, 150, 185, 240]


def seccion_cable_calc(d: dict[str, Any]) -> dict[str, Any]:
    iin = float(d["I"]) if d.get("I") not in ("", None) else None
    p = float(d["P"]) if d.get("P") not in ("", None) else None
    if iin is None and p is None:
        return {"error": "Introduce la intensidad I o la potencia P."}
    longitud = float(d.get("L") or 0)
    if longitud <= 0:
        return {"error": "Introduce la longitud del circuito (m)."}
    dv = float(d.get("dv") or 0)
    if dv <= 0:
        return {"error": "Introduce la caída de tensión máxima (%)."}
    mono = d.get("sum") == "mono"
    u = 230 if mono else 400
    cos = float(d.get("cos") or 1)
    i = iin
    if i is None:
        i = p / (u * cos) if mono else p / (SQRT3 * u * cos)
    gamma = 34 if d.get("mat") == "al" else 56
    factor = 2 if mono else SQRT3
    sreq = (factor * i * longitud) / (gamma * u * (dv / 100))
    elegida = next((s for s in SECCIONES if s >= sreq), None)
    return {"I": i, "Sreq": sreq, "elegida": elegida, "dv": dv, "U": u,
            "mono": mono, "gamma": gamma, "L": longitud, "cos": cos}


def admisible_section_calc(d: dict[str, Any]) -> dict[str, Any]:
    i = float(d.get("I") or 0)
    if i <= 0:
        return {"error": "Introduce la intensidad de diseño I (A)."}
    mat = "al" if d.get("mat") == "al" else "cu"
    factor = 0.76 if mat == "al" else 1
    tabla = [[s, a * factor] for s, a in D.ADMISSIBLE_CU]
    elegida = next((x for x in tabla if x[1] >= i), None)
    if not elegida:
        return {"error": "Intensidad superior a la tabla (240 mm²). Revisa la instalación."}
    return {"I": i, "mat": mat, "chosen": elegida}


def resistencia_tierra_calc(d: dict[str, Any]) -> dict[str, Any]:
    rho = float(d.get("rho") or 0)
    longitud = float(d.get("L") or 0)
    perimetro = float(d.get("perimetro") or 0)
    if rho <= 0:
        return {"error": "Introduce la resistividad del terreno ρ (Ω·m)."}
    tipo = d.get("tipo") or "vertical"
    if tipo == "vertical":
        if longitud <= 0:
            return {"error": "Introduce la longitud del electrodo L (m)."}
        r = rho / longitud
    elif tipo == "horizontal":
        if longitud <= 0:
            return {"error": "Introduce la longitud del conductor L (m)."}
        r = (2 * rho) / longitud
    else:
        if perimetro <= 0:
            return {"error": "Introduce el perímetro P (m) de la placa o malla."}
        r = (0.8 * rho) / perimetro
    ia = float(d["Ia"]) if d.get("Ia") not in ("", None) else None
    rmax = 50 / ia if ia else None
    return {"rho": rho, "L": longitud, "perimetro": perimetro, "R": r, "Ia": ia,
            "Rmax": rmax, "cumple": (r <= rmax) if rmax is not None else None, "tipo": tipo}
