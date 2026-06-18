# Findings — Cadencia Sprint 0

## Repositorios MCP de Ableton evaluados

| Repo | Tools | Bridge | Estado |
|------|-------|--------|--------|
| `ahujasid/ableton-mcp` | 16 | Remote Script TCP | Descartado — insuficiente para co-producción |
| `uisato/ableton-mcp-extended` | ~30 | Remote Script TCP | Descartado — coverage limitado |
| **`jpoindexter/ableton-mcp`** | **200+** | **Max for Live (.amxd)** | **Elegido** |
| `hidingwill/AbletonBridge` | 353 | Max for Live | Fallback si jpoindexter falla |
| `Ziforge/ableton-liveapi-tools` | 220 | TCP JSON | No es MCP nativo — descartado |

## Entorno validado

| Componente | Versión / Ruta |
|------------|----------------|
| Python | 3.12.10 |
| pip | 25.0.1 |
| Git | 2.54.0 |
| uv / uvx | No instalado (instalar en Fase 0) |
| Claude Desktop | Windows Store → `C:\Users\muril\AppData\Local\Packages\Claude_pzs8sxrjxfjjc\LocalCache\Roaming\Claude\` |
| Ableton Live | 12 Suite (Max for Live disponible) |

## Hallazgos críticos del code-review (ya corregidos en el spec)

1. **No hay requirements.txt** — `jpoindexter/ableton-mcp` usa `pyproject.toml` + `uv`. Comando correcto: `pip install -e .`
2. **Entry point no es server.py** — El console script es `ableton-mcp` → `MCP_Server/server.py:main` vía pyproject.toml. Config de Claude Desktop: `command: uvx, args: ["ableton-mcp"]`
3. **Activate.ps1 bloqueado en Windows 11** — Ejecutar `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` antes
4. **Config path no estándar** — Windows Store instala Claude Desktop en ruta de paquete, no en `%APPDATA%\Claude`. Ruta real: `C:\Users\muril\AppData\Local\Packages\Claude_pzs8sxrjxfjjc\LocalCache\Roaming\Claude\claude_desktop_config.json`
5. **Archivo .amxd** — Está en `ableton-mcp/Max for Live Device/AbletonMCP.amxd`
6. **Puerto TCP 9877** — Canal de comunicación M4L ↔ MCP server. Diagnosticar con `netstat -ano | findstr :9877`
7. **Runtimes Python distintos** — `.venv` Python 3.12 para el MCP server; Python embebido de Ableton para el Remote Script (stdlib limitada)
8. **REST API de jpoindexter** — Mencionada en el repo pero no confirmada como estable. Validar en el spike antes de planificar v2 encima

## Decisiones de diseño tomadas

| Decisión | Razón |
|----------|-------|
| Co-piloto activo (no tutor Socrático) | Usuario quiere automatización + co-producción |
| Acción directa sin confirmación (Opción A) | Fluidez > control; Ctrl+Z como undo |
| jpoindexter como base | 200+ tools read+write suficiente; M4L disponible en Suite |
| .venv para Python | Aislamiento, sin conflictos |
| stdio como transporte | Local, nativo en Claude Desktop y CLI |

## Tensiones de diseño documentadas

- **Ctrl+Z y acciones compuestas:** el AI ejecuta múltiples sub-acciones. Cada una requiere su propio Ctrl+Z. Algunas acciones M4L pueden no aparecer en el undo stack.
- **"Hazme un track" vs filosofía pedagógica:** la generación bajo instrucción explícita del usuario está permitida. La generación autónoma sin instrucción está fuera de alcance.
- **REST API para v2:** no confirmar como hecho hasta validar en el spike que el endpoint existe y es estable.

## Hallazgos del spike (2026-06-11) — todos resueltos

1. **Trampa de PyPI (crítico):** `uvx ableton-mcp` instala `ahujasid/ableton-mcp` v1.2.0 (16 tools), NO el fork jpoindexter v2.0.0 (no publicado en PyPI). La config de Claude Desktop apunta al exe local: `ableton-mcp\.venv\Scripts\ableton-mcp.exe`.
2. **El bridge MCP es el Remote Script, no el M4L:** el device M4L del repo es un chat standalone (Ollama/OpenAI/Claude API) que no usa el MCP server, y solo existe como `.maxpat` sin compilar. El camino oficial para Claude Desktop es: MCP server (stdio) → Remote Script (TCP 9877). Instalación por archivos en `%APPDATA%\Ableton\Live 12.3\Preferences\User Remote Scripts\AbletonMCP\` y `C:\ProgramData\Ableton\Live 12 Suite\Resources\MIDI Remote Scripts\AbletonMCP\`.
3. **Incompatibilidad SDK mcp:** el repo pide `mcp>=1.3.0`; con mcp 1.27.2 `FastMCP(description=...)` lanza TypeError → renombrado a `instructions=`.
4. **APIs de notas deprecadas (crítico):** el Remote Script usaba `set_notes`/`get_notes`/`remove_notes`/`get_selected_notes` (deprecadas desde Live 11). En Live 12.3 disparan un diálogo modal que bloquea el bridge (cuelgues "No data received"). Parcheado con `add_new_notes` + `MidiNoteSpecification`, `get_notes_extended`, `remove_notes_extended` (helpers `_compat_*`).
5. **Recarga de Remote Scripts:** alternar la superficie de control re-instancia la clase pero NO re-importa el módulo Python (cache). Cambios de código requieren reiniciar Ableton.
6. **REST API validada:** `python MCP_Server/rest_api_server.py` (puerto 8000) responde `/health` y `/api/session` con estado real. v2 desbloqueada.
7. **128 tools MCP reales** (no 200+; esa cifra cuenta los comandos del REST API). Suficientes para co-producción: pistas, clips, notas, tempo, devices, mezcla, transporte.

## Compatibilidad MCP entre clientes

MCP es estándar abierto. Clientes compatibles: Claude Desktop, Claude Code CLI, Cursor, VS Code + Copilot, Windsurf, Cline. Para LLMs sin soporte MCP (OpenAI, Ollama, Groq) → REST API de jpoindexter (pendiente validar).

---

# Findings — Cadencia Sprint 1 (grounding de código, 2026-06-13)

## Estructura del bridge (`AbletonMCP_Remote_Script/__init__.py`, 7046 líneas)
- Dispatch por `command_type` (string) → método `_xxx`. Bloques en líneas ~266–920.
- Direccionamiento por índice: `self._song.tracks[i].devices[j].parameters[k]`.
- Métodos clave para Sprint 1:
  - `_get_device_parameters(track_index, device_index)` — línea 2127
  - `_set_device_parameter(track_index, device_index, parameter_index, value)` — línea 2168 (clampa a min/max, valida `is_enabled`)
  - `_load_instrument_or_effect(track_index, uri)` — línea 1703
  - `_get_track_info(track_index)` — línea 1791
  - `_generate_drum_pattern(track_index, clip_index, style, length)` — línea 3781
  - Helpers `_compat_*` (notas Live 12) — líneas 2257–2271

## L6 — master/returns
- `song.master_track` es objeto aparte (NO está en `song.tracks`). `song.return_tracks[]` para returns.
- Plan: `_resolve_track(idx)`: -1→master, ≤-2→return[abs(idx)-2], resto→tracks[idx].
- Inyectar solo en métodos de DEVICE (no clip/arm: el master no tiene `clip_slots`).

## L1 — racks anidados
- Los racks exponen `device.chains[]`; cada chain tiene `.devices[]`.
- Plan: `_resolve_device(track, "d/c/d/…")` — ruta de nº IMPAR de segmentos (device[/chain/device]*).

## L4 — generadores de género (server, NO Remote Script)
- `MCP_Server/server.py` (2828 líneas) registra tools FastMCP que mandan command_types por TCP.
- `_generate_drum_pattern` existente normaliza el estilo (`hip_hop`→`hiphop`) y usa GM: KICK 36, SNARE 38, CLOSED_HH 42, OPEN_HH 46, CLAP 39.
- Plan L4: componer notas en el server y empujarlas con `add_notes_to_clip` (ya funciona). Firma con `seed`/`spice`, contrato `_compose(profile, rng, spice)`.

## Firmas rítmicas (de `guia_basica_de_producccion.md` §5)
- **Drill:** hats en tresillos espaciados a 3/4 de compás; caja desplazada al **tiempo 4** (no al 3); open hat en tiempo 1; slides de 808 en el 4º compás (Glide → conecta con L1).
- **Trap:** hats rellenos + rolls/ráfagas de tresillos + rampa de velocity (efecto glitch Roddy Ricch).
- **Boom-bap (J Dilla):** velocity variada manual; caja arrastrada unos ms tarde; hats semicorcheas lineales + cowbell/open hat en 2º compás; groove "Swing MPC 3000 8ths 57" (en Sprint 1 se EMULA con micro-offsets; el groove nativo del Groove Pool queda como mejora futura).

---

# Findings — Sprint 2 Fase 0 (grounding del Arrangement, 2026-06-15)

Grep en `AbletonMCP_Remote_Script/__init__.py` (7000+ líneas). Estado real del soporte de Arrangement:

## Lo que YA existe (sección "ARRANGEMENT VIEW", línea ~3414)
- `_create_clip` (línea 2356) = **solo Session**: `clip_slot.create_clip(length)`. NO crea en la timeline.
- `_get_arrangement_length` (3416): usa `song.last_event_time` (por eso marcaba ~2924 con tomas viejas — es el último evento, no se resetea al borrar clips).
- `_set_arrangement_loop` (3430), `_jump_to_time` (3448, `song.current_song_time = time`), locators/cue points.
- `_toggle_arrangement_record` (3366): usa `song.record_mode` (toggle — confirma por qué el estado era impredecible).
- **`set_clip_follow_action` (L8) YA está** como command + método (`_set_clip_follow_action`, líneas 1076/~) + `get_clip_follow_action`. → **L8 podría ser casi gratis**: el Remote Script ya lo soporta; falta exponerlo/usarlo bien desde el server y validar.

## Lo que FALTA para L7 (crear clips en la timeline)
- No hay `create_arrangement_clip` / `get_arrangement_clips` / `clear_arrangement`.
- **Plan LOM (a verificar en implementación):** Live 11+ expone en el track:
  - `Track.create_midi_clip(start_time, length)` → crea clip MIDI **en el arrangement** (devuelve el clip; luego se le agregan notas con el camino `_compat_*` que ya funciona).
  - `Track.arrangement_clips` → lista de clips de arrangement (para LEER y matar el punto ciego).
  - Borrado: `Track.delete_clip(clip)` (o `Song.delete_clip`). `clear_arrangement` = iterar y borrar.
  - `Clip.start_marker` / `end_marker`, fades → reubicar/editar.
- **Riesgo:** confirmar el nombre exacto del método de creación en arrangement para Live 12.3 (`create_midi_clip` vs `duplicate_clip_to_arrangement`). Si `create_midi_clip` no existe, fallback: `Track.duplicate_clip_to_arrangement(session_clip, time)`.

## Conclusión Fase 0
- **L7:** agregar 3 command types nuevos (`create_arrangement_clip`, `get_arrangement_clips`, `clear_arrangement`) en el Remote Script + tools en `server.py`. Es lo único que falta para armar estructura determinística (sin grabación en vivo).
- **L8:** ya casi resuelto en el Remote Script — validar y exponer.
- **L2 / L5:** pendientes de grep específico (sidechain routing del device; `song.begin_undo_step/end_undo_step`).

---

# Findings — Sprint 2 Fase 3 (L2: fuente de sidechain, grounding 2026-06-15)

## Estado del código
- NO hay código de sidechain en el Remote Script (`grep sidechain|side_chain|CompressorDevice` → 0 matches).
- El LOM tiene una clase `CompressorDevice` (vista en el índice de API Objects de context7).

## Hipótesis (a verificar empíricamente contra Live 12.3)
- Los **parámetros** del Compressor (`device.parameters`) exponen el sidechain como parámetros automatizables: **"S/C On"** (activar), S/C EQ On/Gain, S/C Gain, S/C Mix, etc. → se pueden setear con `set_device_parameter` / `set_nested_device_parameter` (L1).
- El **"Audio From" (pista FUENTE del sidechain)** es un *routing* de dispositivo, NO un `DeviceParameter`. Históricamente el LOM **no expone** la selección de fuente del sidechain del Compressor.
- **Predicción:** L2 = límite parcial. Activar/ajustar sidechain por código = SÍ. Elegir la pista fuente por código = probablemente NO (igual que L8).

## Plan de verificación (al reconectar Ableton)
1. Cargar un Compressor en una pista (`load_instrument_or_effect` URI del Compressor).
2. `get_device_parameters` → listar TODOS los parámetros y ver cuáles son de sidechain (S/C On, etc.).
3. Buscar cualquier parámetro o propiedad que represente la FUENTE (Audio From). Revisar también `get_device_tree`, routing del track.
4. Si la fuente NO es accesible → documentar L2 como límite duro/parcial (criterio de L2 ya lo contempla). Si SÍ → tool `set_sidechain_source`.

---

# Findings — Sprint 2 Épica A (Dirección Creativa) — brainstorming 2026-06-15

## Decisiones del brainstorming
- **Foco:** EXPANDIR los generadores (opción 3) — mover la composición fuera del ad-hoc. Hallazgo que lo motiva: en toda la producción real del 2026-06-15 (reggaetón, g-funk, isaiah, drill uk) el co-piloto compuso ad-hoc, NO con los 3 generadores L4. Los generadores solo hacían batería.
- **Capas v1:** las 4 — batería + bajo/808 + acordes/armónicos + melodía/lead — MÁS estructura (armar intro/verso/coro/drop con L7).
- **Cimiento nuevo:** un MOTOR ARMÓNICO (tono + modo + progresión → notas) que habilita bajo/acordes/melodía coherentes. Hoy no existe (genre_patterns.py solo sabe de ritmo de batería).
- **Estrategia:** rebanadas verticales. Rebanada 1 = UN género completo end-to-end (4 capas + motor armónico + estructura, chispa 0). Luego Motor de Variación (seed/spice) + system prompt. Luego más géneros + MIDI de referencia (mido + repo free-midi-chords).
- **Primer género:** reggaetón/perreo estilo Feid, faro = "Nieve".

## Referencia "Nieve" — Feid (datos reales, web)
- BPM: **120**. Key: **F# mayor** (rel. menor D#m). Géneros: reggaetón / electrónico / **tech-house**. Lanzada 2022-03-04 (Universal Music Latino).
- Lectura estética: perreo electrónico/club (no dembow clásico de ~92 BPM), sub-bajo profundo, plucks/campanas con reverb, oscuro-melódico, romántico-melancólico ("Ferxxo sound").
- Fuente: musicstax / tunebat (key/BPM algorítmicos — la card listará "F# maj / D#m rel." y el motor armónico trabaja en cualquiera).

## Estado del código a enchufar
- `MCP_Server/genre_patterns.py`: generadores PUROS drill/trap/boombap (solo batería) con contrato `_compose(profile, rng, spice)` y API `generate(genre, length, seed, spice)`. `profile` hoy = DEFAULT_PROFILES (dict por género). spice ya modula probabilidades; seed da reproducibilidad. NO hay melodía/armonía/bajo ni reggaetón.
- `cadencia/` solo tiene `spike/`. No existe `cadencia/creative/`, `cadencia/styles/`, `cadencia/prompts/`.
