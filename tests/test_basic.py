"""Pruebas de asistentes-normativos-lamb.

Cubren las páginas demo y LTI, las APIs de las cuatro herramientas y la
creación de sesiones con el modelo común de lamb-tool-template.
Se ejecutan con:  pytest tests/ -v
"""


def _client():
    from fastapi.testclient import TestClient
    from app.main import app
    return TestClient(app)


def _session(is_instructor: bool = True) -> str:
    from app import db, sessions

    db.init_db()
    uid = db.upsert_user(
        "u-test", "ctx-test", "profe" if is_instructor else "alumno",
        "Persona Test", "test@example.com",
    )
    return sessions.create_session(uid, "rl-test", "ctx-test", is_instructor)


def test_healthz():
    with _client() as c:
        r = c.get("/healthz")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_demo_selector_y_paginas():
    with _client() as c:
        sel = c.get("/demo")
        assert sel.status_code == 200
        for path in ("/demo/rebt", "/demo/paca", "/demo/une", "/demo/convertidor"):
            assert f'href="{path}?session=demo"' in sel.text
            page = c.get(path)
            assert page.status_code == 200, path
            assert "nav_asistentes" not in page.text  # el include ya está resuelto
            assert "Volver a herramientas" in page.text


def test_demo_rebt_api():
    with _client() as c:
        datos = c.get("/demo/rebt/datos")
        assert datos.status_code == 200
        assert "itcs" in datos.json() and "bt52t1" in datos.json()

        cargas = c.post("/demo/rebt/cargas", json={
            "nViv": "2", "potViv": "5750", "servGen": "0", "locCom": "0",
            "garaje": "0", "garTipo": "normal", "plazasVE": "0", "potVE": "3680",
            "suministro": "tri", "nCircuitos": "10", "esquema": "TT",
            "electAlta": False, "tarifaNoct": False, "conSPL": False,
        })
        assert cargas.status_code == 200, cargas.text
        rc = cargas.json()
        assert rc["total"] > 0 and "componentes" in rc and "iga" in rc

        prot = c.post("/demo/rebt/proteccion", json={
            "esquema": "TN", "U0": "230", "Zs": "1", "Ia": "100", "neutro": "si",
        })
        assert prot.status_code == 200
        assert prot.json()["cumple"] is True

        doc = c.post("/demo/rebt/doc", json={
            "grupo": "a", "pot": "50000", "exterior": True, "modo4": False,
        })
        assert doc.status_code == 200
        assert doc.json()["grupo"] == "a"

        ve = c.post("/demo/rebt/ve", json={"caso": "uni", "inUni": "16", "inCole": ""})
        assert ve.status_code == 200
        assert "fila" in ve.json()

        seccion = c.post("/demo/rebt/seccion", json={
            "I": "10", "P": "", "L": "20", "dv": "3", "sum": "mono",
            "mat": "cu", "cos": "1",
        })
        assert seccion.status_code == 200
        assert seccion.json()["elegida"] > 0

        adm = c.post("/demo/rebt/admisible", json={"I": "20", "mat": "cu"})
        assert adm.status_code == 200
        assert adm.json()["chosen"][0] >= 2.5

        tierra = c.post("/demo/rebt/tierra", json={
            "rho": "100", "L": "10", "perimetro": "0", "tipo": "vertical", "Ia": "10",
        })
        assert tierra.status_code == 200
        rt = tierra.json()
        assert rt["R"] == 10 and rt["Rmax"] == 5 and rt["cumple"] is False


def test_demo_paca_api():
    with _client() as c:
        datos = c.get("/demo/paca/datos")
        assert datos.status_code == 200
        d = datos.json()
        assert d["ok"] is True and d["total"] == len(d["actividades"]) > 100

        acts = c.get("/demo/paca/actividades", params={"sector": "", "q": "combustión"})
        assert acts.status_code == 200
        assert len(acts.json()["items"]) >= 1

        clas = c.get("/demo/paca/clasificar", params={"annex": "I.1", "code": "1.1"})
        assert clas.status_code == 200
        rc = clas.json()
        assert rc["ok"] is True and rc["annex"] == "I.1" and rc["docs"]

        no = c.get("/demo/paca/clasificar", params={"annex": "XX", "code": "0"})
        assert no.status_code == 404

        anexos = c.get("/demo/paca/anexos", params={"q": "combustión"})
        assert anexos.status_code == 200
        assert anexos.json()["total"] >= 1


def test_demo_une_api():
    from app.tools import une_logic as U

    with _client() as c:
        datos = c.get("/demo/une/datos")
        assert datos.status_code == 200
        assert datos.json()["ok"] is True
        assert "VERIF_BLOQUES" in datos.json()

        item_id = U.all_verif_items()[0]["id"]
        post = c.post("/demo/une/verificador", json={"checked": [item_id]})
        assert post.status_code == 200
        r = post.json()
        assert r["ok"] is True and r["resultado"]["totalMarcados"] == 1

        get = c.get("/demo/une/verificador")
        assert get.json()["checked"] == [item_id]

        chk = c.post("/demo/une/checklist", json={"checked": ["0|0"]})
        assert chk.status_code == 200 and chk.json()["ok"] is True
        assert c.get("/demo/une/checklist").json()["checked"] == ["0|0"]

        enc = c.post("/demo/une/encabezado", json={
            "hTitulo": "Proyecto de prueba", "hProm": "Promotora S.L.",
            "hOrg": "Ayuntamiento", "hCodigo": "PR-001",
        })
        assert enc.status_code == 200
        assert "Proyecto de prueba" in enc.json()["texto"]


def test_demo_convertidor_api():
    with _client() as c:
        cfg = c.get("/demo/convertidor/config")
        assert cfg.status_code == 200
        assert "txt" in cfg.json()["supported"]

        up = c.post(
            "/demo/convertidor/convertir",
            files={"file": ("nota.txt", "hola mundo\nlinea 2".encode("utf-8"), "text/plain")},
        )
        assert up.status_code == 200, up.text
        rc = up.json()
        assert rc["ok"] is True
        assert rc["text"].startswith("hola mundo")
        assert rc["downloadName"].endswith(".md")

        dl = c.post("/demo/convertidor/descargar", json={
            "text": rc["text"], "nombre": rc["downloadName"],
        })
        assert dl.status_code == 200
        assert dl.content.decode("utf-8").startswith("hola mundo")
        assert "attachment" in dl.headers["content-disposition"]


def test_lti_rutas_con_sesion():
    token = _session(True)
    with _client() as c:
        sel = c.get(f"/tools?session={token}")
        assert sel.status_code == 200
        for path in ("/tools/rebt", "/tools/paca", "/tools/une", "/tools/convertidor"):
            assert f'href="{path}?session={token}"' in sel.text
            page = c.get(f"{path}?session={token}")
            assert page.status_code == 200, path

        assert c.get(f"/tools/rebt/datos?session={token}").status_code == 200
        cargas = c.post(f"/tools/rebt/cargas?session={token}", json={
            "nViv": "1", "potViv": "5750", "suministro": "mono",
        })
        assert cargas.status_code == 200 and cargas.json()["total"] > 0

        assert c.get(f"/tools/paca/datos?session={token}").status_code == 200
        assert c.get(f"/tools/paca/clasificar?annex=I.1&code=1.1&session={token}").status_code == 200

        assert c.get(f"/tools/une/datos?session={token}").status_code == 200
        enc = c.post(f"/tools/une/encabezado?session={token}", json={"hTitulo": "TFG"})
        assert enc.status_code == 200 and "TFG" in enc.json()["texto"]

        assert c.get(f"/tools/convertidor/config?session={token}").status_code == 200
        up = c.post(
            f"/tools/convertidor/convertir?session={token}",
            files={"file": ("memoria.md", b"# Memoria\ncontenido", "text/markdown")},
        )
        assert up.status_code == 200 and up.json()["ok"] is True

        dl = c.post(
            f"/tools/convertidor/descargar?session={token}",
            json={"text": "# Memoria", "nombre": "memoria.md"},
        )
        assert dl.status_code == 200 and dl.content == b"# Memoria"
