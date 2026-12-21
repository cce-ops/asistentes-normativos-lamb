# Asistentes normativos y documentales (LAMB) — bloque 2 de la consolidación

Herramienta única que agrupa los asistentes normativos y la utilidad documental
de **Projectes d'Enginyeria** sobre la plantilla
[`lamb-tool-template`](https://github.com/Lamb-Project/lamb-tool-template)
(**Python 3.12 + FastAPI + Jinja2 + SQLite + LTI 1.1**) para integrarse como
actividad en Atenea/Moodle.

Consolida en un solo repositorio y una sola app:

- `cce-ops/asistente-rebt-lamb`
- `cce-ops/asistente-paca-lamb`
- `cce-ops/asistente-une157001-lamb`
- `cce-ops/archivo-a-markdown-lamb`

Los repositorios individuales y los originales de Streamlit se mantienen
intactos como archivo.

## Herramientas incluidas (4)

### 📚 Asistentes normativos

| Herramienta | Ruta LTI | Qué hace | ¿IA? |
|-------------|----------|----------|------|
| **Asistente REBT** | `/tools/rebt` | RD 842/2002 (ITC-BT-01 a BT-52): cargas y cuadro, protecciones y tierra, documentación e inspecciones, recargo/vehículo eléctrico, sección de cable, sección admisible y resistencia de tierra | No (cálculo determinista con datos normativos) |
| **Asistente PACA** | `/tools/paca` | Ley 20/2009 (Cataluña): clasificador de actividades por anexo/código, régimen ambiental, autoridad y documentos; explorador de anexos | No |
| **Asistente UNE 157001:2014** | `/tools/une` | Estructura documental del proyecto técnico, verificador de contenidos, checklist de documentos y generador de encabezado inicial | No |

### 📄 Utilidades documentales

| Herramienta | Ruta LTI | Qué hace | ¿IA? |
|-------------|----------|----------|------|
| **Archivo → Markdown** | `/tools/convertidor` | Sube PDF, Word (.docx), PowerPoint (.pptx), Excel, CSV, HTML, TXT o MD y lo convierte a Markdown con MarkItDown; vista previa y descarga del `.md` completo | No |

Además se conserva el **chat** de estudiante con LAMB y el panel de
profesorado (roster, notas y passback al LMS), común a la plantilla.

## Estructura del repositorio

```
.
├── app/
│   ├── main.py              # ensambla FastAPI y monta routers
│   ├── config.py            # boot config (env obligatorios)
│   ├── db.py                # SQLite: usuarios, sesiones, notas, mensajes, actividades
│   ├── settings_store.py    # config en tiempo de ejecución (BD, editada en /admin)
│   ├── sessions.py          # sesiones LTI + sesiones de administración
│   ├── lamb_client.py       # cliente a la API OpenAI-compatible de LAMB
│   ├── lti/
│   │   ├── validation.py    # validación OAuth 1.0a de lanzamientos entrantes
│   │   └── outcomes.py      # replaceResult (envío de notas al LMS)
│   ├── routers/
│   │   ├── lti_launch.py    # puerta de entrada LTI
│   │   ├── chat.py          # chat estudiante ↔ LAMB
│   │   ├── instructor.py    # setup, dashboard, set/send grades
│   │   ├── admin.py         # consola de administración (/admin)
│   │   ├── api.py           # proxy /api/analizar (IA centralizada)
│   │   └── tools.py         # páginas y API de las 4 herramientas (demo y LTI)
│   ├── tools/
│   │   ├── rebt_data.py     # tablas, ITC, normas y grupos BT-04/BT-52
│   │   ├── rebt_engine.py   # cálculos REBT
│   │   ├── paca_data.py     # actividades y regímenes PACA
│   │   ├── paca_logic.py    # búsqueda, clasificación y anexos
│   │   ├── une_data.py      # estructura y requisitos UNE 157001
│   │   ├── une_logic.py     # verificador, checklist y encabezado
│   │   └── converter.py     # conversión a Markdown con MarkItDown
│   ├── static/              # CSS + JS de cada herramienta, chat y utilidades
│   └── templates/           # Jinja2 (selector, nav, 4 herramientas, chat, panel, admin…)
├── tests/
│   ├── conftest.py          # entorno mínimo para tests
│   └── test_basic.py        # healthz, páginas, API demo y API LTI con sesión
├── data/                    # SQLite (volumen en Docker)
├── Dockerfile
├── docker-compose.yaml
├── requirements.txt
├── requirements-dev.txt
├── .env.example
└── LICENSE (GPL-3.0)
```

## Rutas

### Páginas

- **LTI (requieren sesión):** `/tools` (selector), `/tools/rebt`, `/tools/paca`,
  `/tools/une`, `/tools/convertidor`.
- **Demo local:** `/demo` (selector), `/demo/rebt`, `/demo/paca`, `/demo/une`,
  `/demo/convertidor`.

### API

Cada herramienta expone su API con la misma forma bajo
`/demo/<herramienta>/...` (sin sesión) y `/tools/<herramienta>/...` (con sesión
LTI). El frontend elige una u otra base según la ruta de la página.

| Herramienta | Endpoints |
|-------------|-----------|
| **REBT** | `GET datos` · `POST cargas` · `POST proteccion` · `POST doc` · `POST ve` · `POST seccion` · `POST admisible` · `POST tierra` |
| **PACA** | `GET datos` · `GET actividades?sector=&q=` · `GET clasificar?annex=&code=` · `GET anexos?q=&annex=&regime=` |
| **UNE 157001** | `GET datos` · `GET/POST verificador` · `GET/POST checklist` · `POST encabezado` |
| **Convertidor** | `GET config` · `POST convertir` (multipart `file`) · `POST descargar` (JSON `{text, nombre}`) |

## Puesta en marcha local

### Con Docker (recomendado)

```bash
git clone https://github.com/cce-ops/asistentes-normativos-lamb.git
cd asistentes-normativos-lamb
cp .env.example .env
# Edita .env y rellena ADMIN_USERNAME, ADMIN_PASSWORD, PUBLIC_BASE_URL
docker compose up --build
```

La herramienta queda en `http://localhost:8080`.

### Sin Docker

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edita .env y rellena los obligatorios
uvicorn app.main:app --port 8080
```

## Pruebas

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Las pruebas usan `TestClient` (no requieren servidor levantado) y crean una
sesión de prueba en SQLite. Cubren: healthz, selector demo, las 4 páginas demo,
todos los endpoints de API en modo demo y las mismas rutas LTI con sesión.

## Registro en Atenea / Moodle

1. Arranca la herramienta y abre `/admin` (credenciales de `.env`).
2. Rellena:
   - **URL base de LAMB** y **clave de API** (proporcionadas por el equipo LAMB de la UPC).
   - **Consumer key LTI** y **secreto compartido** (el mismo par que pondrás en el LMS).
3. La página te muestra la **URL de lanzamiento LTI** (`PUBLIC_BASE_URL/lti/launch`).
4. En Atenea/Moodle, crea una actividad **Herramienta externa (LTI)** con esa URL, el consumer key y el secreto.
5. Al lanzar la actividad, estudiantes y profesorado llegan a la sesión LTI; el estudiante ve el selector `/tools` y el profesorado el setup/dashboard.

Para probar el flujo LTI sin Atenea se puede usar el simulador oficial
[`lamb-lti-test-tool`](https://github.com/Lamb-Project/lamb-lti-test-tool)
siguiendo `docs/testing-with-lti-test-tool.md` de `lamb-tool-template`.

## Consolidación (qué cambia respecto a las cuatro herramientas previas)

- Un único `/tools` pasa a ser el **selector** de las 4 herramientas; cada
  herramienta vive en `/tools/rebt`, `/tools/paca`, `/tools/une` y
  `/tools/convertidor`.
- Los endpoints de demo que antes eran genéricos (`/demo/datos`, etc.) se han
  **namespaced** por herramienta (`/demo/rebt/datos`, `/demo/paca/datos`,
  `/demo/une/datos`, `/demo/convertidor/...`) para evitar colisiones, y se han
  añadido sus equivalentes LTI protegidos (`/tools/<herramienta>/...`).
- El JS de cada herramienta calcula su base de API según la ruta
  (`/tools/...` en LTI, `/demo/...` en pruebas).
- Navegación común entre las 4 herramientas (`nav_asistentes.html`) y enlace
  de vuelta al selector; `/demo` sirve como selector para pruebas locales.
- La lógica de cálculo y los datos normativos no se han modificado; solo se
  movieron a `app/tools/` del repositorio único.

## Licencia

GPL-3.0 (misma que `lamb-tool-template`), para poder plegarse después al
ecosistema LAMB como extensión.
