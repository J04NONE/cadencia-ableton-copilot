# Spike Results — Cadencia Sprint 0

**Fecha del spike:** 2026-06-11
**Repo probado:** `jpoindexter/ableton-mcp`
**Versión del repo:** commit `fa4f9ec40dcf536f7d15794ed82f09e53fbda430` (2026-05-01), paquete v2.0.0
**Entorno:** Windows 11 · Python 3.12.10 (.venv) · Ableton Live 12.3 Suite · mcp SDK 1.27.2

---

## Resultados por test

| # | Test | Resultado | Latencia | Notas |
|---|------|-----------|----------|-------|
| T1 | Lectura de estado | **PASS** | 0.87 s | `get_session_info` devuelve tempo, compás, nº de pistas reales |
| T2 | Escritura básica (crear pista MIDI) | **PASS** | 2.1 s total | `create_midi_track` 1.0 s + `set_track_name` 1.0 s; pista "Bajo" visible en Ableton |
| T3 | Acción compuesta (beat 90bpm + kick) | **PASS** | 5.2 s total (~1 s por sub-acción) | tempo 90 + pista "Drums" + clip 4 beats + patrón hip-hop de 12 notas |
| T4 | Co-edición (usuario mueve nota → AI lee) | **PASS** | 0.87 s | Kick movido a mano de 0.0 → 0.25 en el piano roll; `get_clip_notes` refleja el cambio |
| T5 | Latencia promedio | **PASS** | ~1.0 s por comando | Todas las acciones individuales muy por debajo del objetivo ≤ 3 s |
| T6 | Multi-cliente (Claude Code CLI) | **PASS** | — | `claude -p` con `.mcp.json` respondió `tracks=6 tempo=90` (estado real) |

> Nota T3: la acción compuesta completa (5 sub-acciones) toma ~5 s en total, pero cada
> acción es visible en Ableton en ~1 s. El criterio NFR-6 (≤ 3 s comando → acción
> visible) se cumple por acción; para comandos compuestos el usuario ve progreso
> continuo desde el primer segundo.

## Tools que funcionaron correctamente

- `get_session_info`, `get_clip_notes` (lectura)
- `create_midi_track`, `set_track_name`, `set_tempo` (escritura básica)
- `create_clip`, `add_notes_to_clip`, `generate_drum_pattern` (notas — tras el parche, ver abajo)
- `health_check` (implícito en cada conexión)
- 128 tools registradas en total en el MCP server (el "200+" del README cuenta los comandos del REST API)

## Tools que fallaron o no existían (y su solución)

| Tool | Error | Workaround |
|------|-------|------------|
| `generate_drum_pattern` (y toda escritura/lectura de notas) | Cuelgue "No data received": el Remote Script usa APIs de notas **deprecadas desde Live 11** (`set_notes`, `get_notes`, `remove_notes`, `get_selected_notes`). Live 12.3 muestra un diálogo modal de advertencia que bloquea la tarea programada en el main thread | **Parcheado**: helpers `_compat_*` en `AbletonMCP_Remote_Script/__init__.py` que usan la API moderna (`add_new_notes` + `MidiNoteSpecification`, `get_notes_extended`, `remove_notes_extended`). Tras el parche, todo funciona sin diálogos |
| `FastMCP(description=...)` (arranque del server) | `TypeError`: el repo pide `mcp>=1.3.0` pero el SDK moderno (1.27.2) renombró el parámetro | Cambiado a `instructions=` en `MCP_Server/server.py` (1 línea) |
| estilo `hip_hop` en `generate_drum_pattern` | El server anuncia `hip_hop` pero el Remote Script esperaba `hiphop` → caía al patrón aleatorio | Normalización de estilo agregada al Remote Script |

## REST API

- **¿El endpoint REST API existe?** **Sí — validado en vivo.**
- Puerto: `8000` (configurable vía `REST_API_PORT`)
- Rutas validadas: `GET /health` y `GET /api/session` devolvieron el estado real de Ableton (tempo 90, 6 pistas)
- Arranque: `.venv\Scripts\python.exe MCP_Server\rest_api_server.py` (requiere extras `[rest]`, ya instalados)
- Esto desbloquea el roadmap v2 (web app React via REST)

## Hallazgos críticos adicionales

1. **Trampa de PyPI:** `uvx ableton-mcp` instala el paquete de **ahujasid v1.2.0 (16 tools)**, NO el fork de jpoindexter v2.0.0. La config de Claude Desktop debe apuntar al exe del `.venv` local: `ableton-mcp\.venv\Scripts\ableton-mcp.exe`.
2. **El bridge real para MCP es el Remote Script, no el M4L:** el device Max for Live del repo es una alternativa *standalone* (chat con Ollama/OpenAI dentro de Ableton) que ni usa el MCP server, y además solo existe como `.maxpat` (hay que compilarlo en Max). El plan original asumía M4L — corregido a Remote Script (instalación 100 % por archivos).
3. **Recarga de scripts:** alternar la superficie de control NO recarga el módulo Python (queda cacheado). Para cargar código nuevo del Remote Script hay que **reiniciar Ableton**.
4. **Diálogo modal de Live 12:** la primera vez que un script usa APIs legacy de notas, Live muestra un modal que bloquea el bridge hasta que el usuario responde. Con el parche moderno ya no aparece.

## Decisión go/no-go

**Decisión: GO** ✅

**Razón:** Los 6 tests pasan. El loop completo (lenguaje natural → MCP → Remote Script →
Ableton → relectura) funciona con latencia ~1 s por acción, muy por debajo del objetivo
de 3 s. La co-edición en tiempo real (HU-D1) está demostrada. El REST API existe y
responde, desbloqueando v2. Los problemas encontrados (APIs deprecadas, SDK
incompatible) se resolvieron con parches mínimos y documentados.

**Próximos pasos:**

- [x] Spike completado — GO
- [ ] Reiniciar Claude Desktop para cargar el MCP server (config ya escrita)
- [ ] Empezar system prompt del co-piloto en `cadencia/prompts/system_prompt.md`
- [ ] Redactar lección "Mi primer beat" en `cadencia/curriculum/`
- [ ] Considerar PR upstream a jpoindexter/ableton-mcp con el parche de compatibilidad Live 12
