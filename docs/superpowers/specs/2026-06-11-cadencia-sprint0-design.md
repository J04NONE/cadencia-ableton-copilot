# Cadencia — Diseño del Sprint 0

**Fecha:** 2026-06-11
**Estado:** Aprobado para implementación
**Versión:** 1.1 — corregido post code-review (2026-06-11)

---

## 1. Resumen ejecutivo

**Cadencia** es un co-piloto de producción musical con capa pedagógica. El AI actúa directamente en Ableton Live en tiempo real mientras narra sus decisiones en lenguaje natural — el usuario aprende produciendo, no estudiando.

> *Historia del pivot (2026-06-11):*
> La visión original del charter era un tutor Socrático que **solo lee** (control deshabilitado por defecto). El brainstorming la reemplazó por un **co-piloto activo**: el AI ejecuta acciones en el DAW inmediatamente y el usuario ve los cambios en tiempo real. La capa pedagógica se mantiene como narración de decisiones, no como restricción de acciones. El charter [Cadencia_Charter.md](../../../Cadencia_Charter.md) ya fue reescrito a esta visión; conserva una nota del pivot al inicio.

---

## 2. Problema y visión

### Problema

La curva de aprendizaje de Ableton Live es brutal para un principiante total. Los tutoriales de YouTube son pasivos. El usuario se pierde antes de hacer su primer beat.

### Visión del producto

Un asistente que **co-produce contigo** en tiempo real: entiende tus intenciones en lenguaje natural, actúa en el DAW, y explica cada decisión. Tú y el AI trabajan la misma sesión simultáneamente — aprendes observando, preguntando, y modificando lo que el AI hace.

### Ejemplo de sesión

```text
Usuario: "quiero un beat de 90bpm con kick y bajo"

AI actúa en Ableton:
  → ajusta tempo a 90bpm
  → crea pista MIDI "Drums"
  → carga Drum Rack
  → dibuja patrón de kick en compás 1
  → crea pista MIDI "Bass"
  → carga Wavetable con preset de bajo

AI narra (en español, lenguaje llano):
  "Ajusté el tempo a 90 BPM — es el rango típico del hip-hop.
   Creé dos pistas MIDI: Drums con un Drum Rack y Bass con Wavetable.
   En Drums dibujé el kick en los tiempos 1 y 3, que es el patrón más
   básico. ¿Quieres escucharlo así o empezamos con algo diferente?"

Usuario: (mueve notas en el piano roll manualmente)

AI lee el estado actualizado:
  "Veo que moviste el kick al tiempo 2 — eso le da un sabor más
   off-beat, más funk. Interesante elección."
```

---

## 3. Usuarios y contexto

- **Usuario primario:** Persona sin experiencia técnica musical que abre Ableton por primera vez o lleva pocas horas.
- **Nivel técnico:** Puede tener experiencia en ingeniería de software — los conceptos de programación son un puente válido.
- **Entorno:** Windows 11, Ableton Live 12 **Suite** (tiene Max for Live).
- **Interface principal Sprint 0:** Claude Desktop + Claude Code CLI.

---

## 4. Arquitectura técnica

### 4.1 Diagrama de componentes

```text
┌─────────────────────────────────────────────────────┐
│                   CLIENTE AI                        │
│  Claude Desktop  │  Claude Code CLI  │  (futuro: Web)│
└──────────────────┬──────────────────────────────────┘
                   │ MCP Protocol (stdio)
                   ▼
┌─────────────────────────────────────────────────────┐
│              MCP SERVER (Python .venv)              │
│         jpoindexter/ableton-mcp                     │
│  - 200+ tools (read + write)                        │
│  - Transport: stdio (Claude Desktop/CLI)            │
│  - REST API local (puerto configurable) *           │
└──────────────────┬──────────────────────────────────┘
                   │ TCP localhost:9877
                   ▼
┌─────────────────────────────────────────────────────┐
│          MAX FOR LIVE DEVICE (AbletonMCP.amxd)      │
│  (instalado en Ableton Live 12 Suite)               │
│  - Bridge entre MCP server y Ableton Live API       │
│  - Corre dentro del proceso de Ableton              │
└──────────────────┬──────────────────────────────────┘
                   │ Ableton Live Object Model (LOM)
                   ▼
┌─────────────────────────────────────────────────────┐
│            ABLETON LIVE 12 SUITE                    │
│  - Tracks, clips, devices, mixer, arrangement       │
│  - El usuario interactúa aquí también               │
└─────────────────────────────────────────────────────┘

* REST API: documentada en el repo pero no validada en el spike.
  Confirmar disponibilidad antes de usarla en roadmap v2.
```

### 4.2 Stack tecnológico

| Componente | Tecnología | Razón |
|---|---|---|
| Lenguaje del MCP server | Python 3.12 (.venv) | Ecosistema nativo del bridge |
| Runtime interno de Ableton | Python embebido (limitado) | Distinto al .venv — no importar libs externas aquí |
| Aislamiento de dependencias | `.venv` | Sin conflictos con otros proyectos |
| Protocolo MCP | stdio | Local, sin overhead, nativo en Claude Desktop |
| Bridge Ableton | Max for Live device (.amxd) | Acceso completo al Live Object Model |
| Repo base | `jpoindexter/ableton-mcp` | 200+ tools read+write, Suite compatible |
| Control de versiones | Git | Estándar |
| Docs / currículo | Markdown en repo | Fácil de iterar, sin base de datos |

### 4.3 Por qué `jpoindexter/ableton-mcp`

| Repo | Tools | Max for Live | Read | Write | Veredicto |
|---|---|---|---|---|---|
| `ahujasid/ableton-mcp` | 16 | No | básico | básico | Insuficiente para co-producción |
| `uisato/ableton-mcp-extended` | ~30 | No | ✅ | ✅ | Mejor, pero coverage limitado |
| **`jpoindexter/ableton-mcp`** | **200+** | **Sí** | **✅** | **✅** | **Elegido** |
| `hidingwill/AbletonBridge` | 353 | Sí | ✅ | ✅ | Más completo pero setup muy complejo |
| `Ziforge/ableton-liveapi-tools` | 220 | Sí | ✅ | ✅ | No es MCP nativo — descartado |

### 4.4 Compatibilidad de clientes MCP

El MCP server funciona en cualquier cliente que implemente el protocolo:

| Cliente | Soporte MCP | Uso en Cadencia |
|---|---|---|
| Claude Desktop | ✅ nativo | Shell principal del Sprint 0 |
| Claude Code CLI | ✅ nativo | Desarrollo y pruebas |
| Cursor | ✅ nativo | Alternativa de IDE |
| VS Code + Copilot | ✅ | Opcional |
| Windsurf / Cline | ✅ | Opcional |
| Web app propia (v2) | Via REST API* | Sprint futuro |
| OpenAI / Ollama / Groq | Via REST API* | No dependen de MCP |

### 4.5 Modo de acción: directo sin confirmación

El usuario eligió **Opción A**: el AI actúa en el DAW inmediatamente al recibir el comando. No hay gate de confirmación por defecto.

Rationale: la fluidez de la co-producción es el valor principal. Un gate para cada acción rompería el flujo.

> **Limitación de Ctrl+Z:** acciones compuestas del AI (ej. crear beat = 6 sub-acciones) requieren múltiples Ctrl+Z separados. Algunas acciones disparadas por M4L pueden no aparecer en el undo stack de Ableton. Tener esto en cuenta al diseñar la UX del co-piloto.
>
> **Tensión filosófica documentada:** el criterio de éxito 3 del spike ("beat de 90bpm con kick") se solapa con el patrón "hazme un track" que el spec original marcó como anti-patrón. La decisión tomada es que el co-piloto activo **sí puede generar** cuando el usuario lo pide explícitamente — lo que está fuera de alcance es la generación autónoma sin instrucción.

---

## 5. Herramientas clave del MCP

Las 200+ tools de jpoindexter cubren:

### Read (lectura de estado)

- `get_session_info` — tempo, time signature, nº de tracks, vista activa
- `get_tracks` — lista completa de tracks con propiedades
- `get_track_info` — detalle de una pista: clips, devices, routing
- `get_clip_info` — notas MIDI, longitud, loop, cuantización
- `get_device_info` — parámetros de un dispositivo
- `get_selected_track` — qué track tiene el foco actual
- `get_current_view` — Session vs Arrangement

### Write (acciones en el DAW)

- `create_midi_track` / `create_audio_track`
- `set_tempo`, `set_time_signature`
- `load_instrument` — carga preset desde el browser
- `create_clip` — crea clip MIDI en una pista
- `add_notes` — dibuja notas en un clip
- `set_track_volume`, `set_track_pan`, `mute_track`, `solo_track`
- `fire_scene`, `stop_all_clips`
- `start_playback`, `stop_playback`
- `undo` — deshacer la última acción

### Tools pedagógicas a agregar (post-spike)

Estas no existen en jpoindexter — las construimos encima:

- `describe_state_for_beginner` — traduce el estado técnico a términos de principiante
- `explain_last_action` — narra en lenguaje llano la acción que el AI acaba de hacer
- `suggest_next_step` — propone el siguiente micro-paso basado en el estado actual

---

## 6. Objetivo y criterio del Spike

### Objetivo

Validar que el loop completo funciona: **lenguaje natural → acción en DAW → cambio visible → AI lee el cambio**.

### Criterio de éxito (todos deben pasar)

| # | Test | Criterio |
|---|---|---|
| 1 | Lectura de estado | Claude responde con el número real de pistas de Ableton |
| 2 | Escritura básica | "crea una pista MIDI" → aparece en Ableton en < 3 segundos |
| 3 | Acción compuesta | "beat de 90bpm con kick" → tempo + pista + notas creados |
| 4 | Co-edición | Usuario mueve nota manualmente → Claude lo detecta al releer |
| 5 | Latencia | Tiempo comando → acción visible ≤ 3 segundos en promedio |
| 6 | Multi-cliente | El mismo MCP funciona desde Claude Code CLI además de Desktop |

### Criterio de fallo

Si los tests 1-3 fallan y jpoindexter no funciona en 3 días → evaluar `hidingwill/AbletonBridge` o construir un Remote Script mínimo propio sobre `ahujasid`.

---

## 7. Plan del Spike — día a día

### Pre-requisitos validados

- [x] Python 3.12.10 instalado
- [x] Git 2.54 instalado
- [x] Claude Desktop instalado (Windows Store)
- [x] Ableton Live 12 Suite instalado
- [x] Max for Live disponible (incluido en Suite)

### Pre-flight: instalar uv

`jpoindexter/ableton-mcp` usa `pyproject.toml` + `uv` — **no tiene `requirements.txt`**. Instalar `uv` antes de empezar:

```powershell
pip install uv
uv --version
```

### Pre-flight: habilitar scripts de PowerShell

Windows 11 bloquea `.ps1` por defecto. Ejecutar una sola vez:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### Día 1 — Setup del bridge

#### Mañana (2-3 horas) — Instalar el MCP server

```powershell
# Clonar el repo en la carpeta del proyecto
git clone https://github.com/jpoindexter/ableton-mcp
cd ableton-mcp

# Crear .venv con Python 3.12 y activar
python -m venv .venv
.venv\Scripts\Activate.ps1

# Instalar el paquete (usa pyproject.toml, NO requirements.txt)
pip install -e .

# Verificar que el command quedó disponible
ableton-mcp --help
```

> **Runtimes distintos:** el `.venv` Python 3.12 corre el MCP server. El código que corre *dentro de Ableton* usa el intérprete embebido de Ableton con stdlib limitada. Son runtimes separados — no importar librerías externas en el Remote Script.

#### Mañana — Instalar el Max for Live device

El archivo `.amxd` está dentro del repo clonado:

```text
ableton-mcp/
└── Max for Live Device/
    └── AbletonMCP.amxd      ← este es el archivo
```

Pasos en Ableton:

1. Abrir Ableton Live 12 Suite
2. En la Vista de Session, crear una pista MIDI vacía
3. Arrastrar `AbletonMCP.amxd` a esa pista MIDI
4. Confirmar que el device muestra estado "Connected"

> **Diagnóstico de puerto:** el M4L device se comunica via TCP en `localhost:9877`. Si el bridge falla silenciosamente, verificar conflicto de puerto:

```powershell
netstat -ano | findstr :9877
```

> Si hay output → otro proceso ocupa el puerto → revisar settings del device en Ableton.

#### Tarde (1-2 horas) — Configurar Claude Desktop

El archivo de configuración en Windows (versión Windows Store) está en:

```text
C:\Users\muril\AppData\Local\Packages\Claude_pzs8sxrjxfjjc\LocalCache\Roaming\Claude\claude_desktop_config.json
```

> Cerrar Claude Desktop completamente (incluyendo el system tray) antes de editar este archivo.

Agregar la sección `mcpServers` al JSON existente:

```json
{
  "mcpServers": {
    "ableton": {
      "command": "uvx",
      "args": ["ableton-mcp"]
    }
  }
}
```

> El entry point del repo es `MCP_Server/server.py:main`, expuesto como console script `ableton-mcp` via `pyproject.toml`. El comando correcto es `uvx ableton-mcp` — no un path a ningún `server.py`.

Después de editar:

1. Reiniciar Claude Desktop
2. Verificar que aparece el ícono MCP activo (hammer icon en la barra)
3. Primer test: "¿cuántas pistas tiene mi sesión actual?"

### Día 2 — Validar write + co-edición

#### Mañana (2 horas)

- Test 2: "crea una pista MIDI llamada Bajo" → verificar en Ableton
- Test 3: "pon el tempo en 90bpm y crea un patrón básico de kick"
- Medir latencia con cronómetro entre comando y acción visible

#### Tarde (2 horas)

- Test 4: mover notas manualmente en Ableton → pedir a Claude "¿qué notas hay en el clip de Drums?"
- Test 6: repetir los tests desde Claude Code CLI
- Documentar resultados en `docs/spike-results.md`

### Día 3 — Buffer y decisión

- Si todo pasó → **go**: empezar system prompt del tutor y tools pedagógicas
- Si jpoindexter falla → evaluar `hidingwill/AbletonBridge`
- Si falla latencia → investigar configuración del M4L device (polling interval)

---

## 8. Estructura de archivos del proyecto

```text
Proyecto ableton/
├── ableton-mcp/                    # Repo clonado (jpoindexter) — no modificar en spike
│   ├── .venv/                      # Entorno virtual Python 3.12
│   ├── MCP_Server/
│   │   └── server.py               # Entry point real del MCP server
│   ├── Max for Live Device/
│   │   └── AbletonMCP.amxd         # Bridge M4L — se instala en Ableton
│   └── pyproject.toml              # Build config (NO hay requirements.txt)
├── cadencia/                       # Código propio de Cadencia (post-spike)
│   ├── prompts/
│   │   └── system_prompt.md        # Rol del AI co-piloto
│   ├── tools/
│   │   └── pedagogical_tools.py    # Tools pedagógicas custom
│   └── curriculum/
│       └── mi-primer-proyecto.md   # Lección 1 en Markdown
├── docs/
│   ├── superpowers/
│   │   └── specs/
│   │       └── 2026-06-11-cadencia-sprint0-design.md
│   └── spike-results.md            # Notas del spike (llenar durante el spike)
└── Cadencia_Charter.md             # Charter del proyecto (referencia)
```

---

## 9. Decisiones de diseño y su razón

| Decisión | Alternativa descartada | Razón |
|---|---|---|
| Acción directa sin confirmación | Gate de confirmación (spec original) | La fluidez es el valor core. Ctrl+Z actúa como undo (con limitaciones documentadas). |
| jpoindexter (Max for Live) | ahujasid (Remote Script TCP) | 200+ tools cubre co-producción real; ahujasid tiene solo 16 |
| `.venv` para Python | uvx / global install | Aislamiento de dependencias, sin conflictos, reproducible |
| stdio como transporte | HTTP/WebSocket | Local, sin overhead, nativo en Claude Desktop y CLI |
| Claude Desktop como shell | Web app propia | Cero frontend en Sprint 0; valida hipótesis primero |
| REST API como futuro bridge | Solo MCP | Permite conectar cualquier LLM o web app en v2 sin cambiar el server (*pendiente validar) |

---

## 10. Fuera de alcance — Sprint 0

- System prompt del tutor pedagógico (post-spike)
- Tools pedagógicas custom (`describe_state_for_beginner`, etc.)
- Currículo de lecciones en Markdown
- Web app / frontend propio
- Multiusuario, cuentas, autenticación
- Soporte a otros DAWs
- Generación autónoma de música **sin instrucción explícita del usuario**

---

## 11. Hacia dónde sigue (post-sprint 0)

- **Sprint 1:** System prompt del co-piloto + tools pedagógicas + lección "Mi primer proyecto"
- **Sprint 2:** Currículo de 3-5 lecciones + historial de sesión
- **Sprint 3:** Web app React al lado de Ableton (via REST API del MCP server, pendiente validar)
- **Futuro:** Voz (TTS/STT), detección de estado emocional del usuario, export de progreso

---

## 12. Glosario (para el usuario principiante en Ableton)

| Término técnico | Qué significa en práctica |
|---|---|
| Track / Pista | Una fila en Ableton donde pones sonidos. Drum = ritmo, Bass = bajo. |
| MIDI | Instrucciones de "toca esta nota" — no es sonido, es datos. El sonido lo hace el instrumento (plugin). |
| Audio track | Graba sonido real (micrófono, guitarra). Diferente a MIDI. |
| Clip | Una cajita dentro de una pista que contiene notas o audio. |
| Device / Dispositivo | Plugin de instrumento (Wavetable, Drum Rack) o efecto (reverb, delay). |
| Session View | La cuadrícula de clips — ideal para improvisar. |
| Arrangement View | La línea de tiempo — ideal para estructurar una canción. |
| Max for Live | Entorno de programación visual dentro de Ableton Suite. Lo usamos para el bridge de IA. |
| BPM | Beats per minute — la velocidad del proyecto. 90 = lento/hip-hop, 128 = house/electrónico. |
| Remote Script | Plugin de Python que corre dentro de Ableton y permite controlarlo desde afuera. |
| LOM | Live Object Model — la API interna de Ableton. El mapa de todo lo que se puede controlar. |
