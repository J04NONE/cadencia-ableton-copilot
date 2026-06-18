# 🎵 Cadencia — AI Music Production Co-Pilot for Ableton Live

> **Un co-piloto de producción musical con IA que actúa en Ableton Live en tiempo real, narra cada decisión en lenguaje llano, y te enseña mientras co-produces.**

Cadencia no es "otro controlador MCP para Ableton". Es el **cerebro musical** que decide *qué* hacer artísticamente y *cómo explicarlo* a un productor, mientras ejecuta acciones directamente en tu sesión de Ableton Live.

---

## ✨ Demo

| Qué puedes hacer | Cómo se lo pides |
|---|---|
| 🥁 **Generar un beat** | *"Crea un beat de drill a 140 BPM con kick, caja al tiempo 4 y hats en tresillos"* |
| 🎸 **Diseñar sonido** | *"Activa el Glide del 808 en el rack anidado"* |
| 🎛️ **Mezclar** | *"Pon un sidechain del kick al bajo"* |
| 📐 **Estructurar** | *"Arma intro→verso→coro→drop en la timeline"* |
| 🎹 **Componer** | *"Haz un verso en D#m con campanas y sub grave al estilo Feid"* |

---

## 🏗️ Arquitectura

```
Tú (lenguaje natural)
    │
    ▼
🧠 Orquestador de Co-producción (modelo + system prompt + criterio musical)
    │
    ▼
🔌 MCP Server (Python / FastMCP) — 141 tools
    │
    ▼
🎛️ Ableton Remote Script (Python, TCP 9877)
    │
    ▼
⚡ Ableton Live 12 Suite (Live Object Model)
    │
    ▼
🎧 Escuchas & editas en tu sesión — en tiempo real
```

### Componentes clave

| Componente | Tecnología | Propósito |
|---|---|---|
| **`cadencia/creative/`** | Python puro (sin Ableton) | Motor armónico, compositores por capa, sistema de Style Cards |
| **`ableton-mcp/MCP_Server/`** | Python + FastMCP | Puente MCP con 141 tools de control para Ableton |
| **`ableton-mcp/AbletonMCP_Remote_Script/`** | Python (Live API) | Control directo del Live Object Model vía TCP |
| **`cadencia/styles/`** | Markdown + YAML | Style Cards: fichas de estilo musical (reggaetón, drill, trap...) |

---

## 🔥 Lo que hace único a Cadencia

### ✅ Acción directa sin confirmación
El co-piloto ejecuta tu comando inmediatamente en Ableton. **Sin gates, sin modales.** Ctrl+Z es tu undo. La fluidez de la co-producción es el valor core.

### ✅ Narración pedagógica obligatoria
Cada acción del AI va acompañada de una explicación en lenguaje llano: *"Puse el tempo a 120 BPM porque es el rango del perreo electrónico"*. Aprendes por inmersión.

### ✅ 7 limitaciones técnicas resueltas del MCP original
Superamos los puntos ciegos del bridge `jpoindexter/ableton-mcp`:

| # | Limitación | Solución | Estado |
|---|---|---|---|
| **L1** | Parámetros en racks anidados (Glide del 808) | `_resolve_device()` por ruta | ✅ Resuelta |
| **L2** | Routing de sidechain (Audio From) | `get/set_sidechain_source` | ✅ Resuelta |
| **L4** | Patrones por género (drill/trap/boombap) | `genre_patterns.py` + seed/spice | ✅ Resuelta |
| **L5** | Undo agrupado en acciones compuestas | `begin/end_undo_group` | ✅ Resuelta |
| **L6** | Devices en Master/Returns | `_resolve_track()` índice especial | ✅ Resuelta |
| **L7** | Edición en Arrangement View | `create/get/clear_arrangement_clip` | ✅ Resuelta |
| **L8** | Follow Actions | 🚫 Límite de plataforma (Live 12 LOM) | Mitigado por L7 |

### ✅ 4 generadores de patrones idiomáticos
Basados en investigación real de técnicas de producción (Mosty, Tainy, Ovy on the Drums, Clams Casino) con control de **seed** (reproducibilidad) y **spice** (variación).

### ✅ Motor armónico completo
Tono + modo + progresión por grados romanos → acordes reales con voicing → bajo, acordes y melodía coherentes.

### ✅ Style Cards
Fichas de estilo en Markdown/YAML que definen: paletas de sonido, progresiones, firmas rítmicas, mezcla, humanización y estructura por sección. Una Style Card = un género completo.

---

## 🧱 Stack técnico

| Capa | Tecnología |
|---|---|
| **Lenguaje** | Python 3.12+ |
| **MCP Framework** | `mcp[cli]` (SDK oficial Model Context Protocol) |
| **Bridge Ableton** | Remote Script + Max for Live (TCP 9877) |
| **REST API** | FastAPI + Uvicorn (puerto 8000) |
| **Composición musical** | Lógica pura en Python (sin dependencias de IA externas) |
| **Style Cards** | YAML + Markdown front-matter |
| **Testing** | pytest |
| **DAW** | Ableton Live 12 Suite |

---

## 🚀 Quick Start

### Prerrequisitos

- Ableton Live 12 Suite (con Max for Live)
- Python 3.12+
- Git

### 1. Clonar e instalar

```bash
git clone https://github.com/tu-usuario/cadencia-ableton-copilot.git
cd cadencia-ableton-copilot/ableton-mcp

# Crear entorno virtual e instalar dependencias
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -e ".[rest]"
```

### 2. Instalar el Remote Script en Ableton

```bash
# Copiar a las DOS rutas (Windows):
# 1. %APPDATA%\Ableton\Live 12.x\Preferences\User Remote Scripts\AbletonMCP\
# 2. C:\ProgramData\Ableton\Live 12 Suite\Resources\MIDI Remote Scripts\AbletonMCP\
```

Luego en Ableton: **Settings → Link, Tempo & MIDI → Control Surface → "AbletonMCP"** (Input/Output en "None").

### 3. Conectar Claude Desktop

Configura `claude_desktop_config.json` apuntando al ejecutable del .venv local:

```json
{
    "mcpServers": {
        "ableton": {
            "command": "C:\\ruta\\a\\cadencia-ableton-copilot\\ableton-mcp\\.venv\\Scripts\\ableton-mcp.exe",
            "args": []
        }
    }
}
```

### 4. ¡A producir!

Abre Ableton, inicia Claude Desktop y empieza a dictar:

> *"Crea un beat de reggaetón a 94 BPM con dembow, bajo 808 y campanas melódicas"*

---

## 📂 Estructura del proyecto

```
cadencia-ableton-copilot/
│
├── README.md                    # Este archivo
├── LICENSE                      # MIT License
├── CHANGELOG.md                 # Historial de cambios
├── .gitignore                   # Exclusiones del repo
│
├── Cadencia_Charter.md          # Charter del producto (visión completa)
├── findings.md                  # Hallazgos técnicos de los sprints
├── progress.md                  # Progreso detallado de desarrollo
├── task_plan.md                 # Plan de tareas del sprint actual
│
├── cadencia/                    # 🧠 IP principal — motor creativo
│   ├── creative/
│   │   ├── harmony.py           #   Motor armónico (escalas, modos, voicings)
│   │   ├── composers.py         #   Compositores por capa (drums, bass, chords, melody)
│   │   ├── section.py           #   Orquestador de secciones
│   │   └── style_loader.py      #   Cargador de Style Cards
│   ├── styles/
│   │   ├── schema.md            #   Esquema de Style Card
│   │   └── reggaeton_feid.md    #   Style Card: Reggaetón estilo Feid
│   ├── tests/                   #   Tests unitarios (22 tests)
│   ├── spike/                   #   Clientes de prueba del spike
│   └── __init__.py
│
├── ableton-mcp/                 # 🔌 Bridge MCP (fork jpoindexter + parches)
│   ├── MCP_Server/
│   │   ├── server.py            #   Server FastMCP (141 tools)
│   │   ├── genre_patterns.py    #   Generadores drill/trap/boombap
│   │   └── rest_api_server.py   #   REST API (FastAPI, puerto 8000)
│   ├── AbletonMCP_Remote_Script/
│   │   └── __init__.py          #   Remote Script (7000+ líneas)
│   └── tests/                   #   Tests del MCP server
│
├── docs/
│   ├── backlog-hu.md            # Backlog de historias de usuario
│   ├── mcp-limitations.md       # Limitaciones del MCP de Ableton
│   ├── spike-results.md         # Resultados del spike técnico
│   ├── research/                # Investigación musical y de producción
│   └── superpowers/             # Specs de diseño y planes
```

---

## 🎯 Roadmap

### ✅ Completado (Sprint 0 + Sprint 1 + Sprint 2 Parte 1)

- ✅ Spike técnico: loop lenguaje natural → acción Ableton → relectura (~1s latencia)
- ✅ 7 limitaciones técnicas resueltas (L1-L7)
- ✅ Motor armónico (escalas, modos, progresiones, voicings)
- ✅ Compositores por capa (drums, bass, chords, melody)
- ✅ Style Cards con front-matter YAML
- ✅ 22 tests unitarios del motor creativo
- ⏳ **Producción real validada**: drill UK, G-funk, Isaiah Rashad, reggaetón

### 🟡 En curso (Sprint 2 Parte 2 — Dirección Creativa)

- ⬜ Más Style Cards (drill, trap, boom-bap, house)
- ⬜ Motor de variación (seed + spice + rangos por capa)
- ⬜ System prompt creativo del co-piloto
- ⬜ MIDI de referencia (`mido`)
- ⬜ Brief Creativo completo

### ⬜ Futuro

- ⬜ Capa pedagógica (narrar el porqué de cada decisión)
- ⬜ Lección guiada "Mi primer beat"
- ⬜ Web app React (vía REST API)
- ⬜ Sistema de voz (TTS/STT)

---

## 📚 Documentación

- [Cadencia Charter](Cadencia_Charter.md) — Visión completa del producto
- [Findings técnicos](findings.md) — Investigación sobre el MCP de Ableton
- [Progreso de desarrollo](progress.md) — Bitácora detallada de cada sesión
- [Limitaciones del MCP](docs/mcp-limitations.md) — Límites conocidos y soluciones
- [Backlog de HU](docs/backlog-hu.md) — Historias de usuario priorizadas
- [Guía básica de producción](docs/research/guia_basica_de_producccion.md) — Tratado de música urbana
- [Compendio de técnicas](docs/research/Compendio_de_Formulas_Musicales_y_Tecnicas_Anti-Genericas.md) — Fórmulas Mosty, Tainy, Ovy, Clams Casino

---

## 🤝 Contribuir

Este proyecto comenzó como un experimento personal de co-producción musical con IA. Si te interesa la música, la producción asistida o el control de DAWs con lenguaje natural, ¡hablemos!

---

## ⚠️ Disclaimer

Este es un proyecto experimental de código abierto. No está afiliado ni respaldado por Ableton AG. "Ableton Live" es una marca registrada de Ableton AG.

---

## 📄 Licencia

MIT License — ver [LICENSE](LICENSE).
