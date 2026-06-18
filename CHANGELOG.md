# Changelog — Cadencia

> Co-piloto de producción musical con IA para Ableton Live.

## [0.2.0] — 2026-06-15 — Sprint 2 (Parte 1): Épica B cerrada

### Added
- **L7 — Arrangement por código**: `create_arrangement_clip`, `get_arrangement_clips`, `clear_arrangement`. Armar estructura intro/verso/coro/drop sin grabación en vivo. Test E2E PASÓ (22 clips en posiciones exactas).
- **L2 — Fuente de sidechain**: `get_sidechain_routing`, `set_sidechain_source`. Routing "Audio From" del Compressor por código (input_routing_type, input_routing_channel). Test E2E PASÓ.
- **L5 — Undo agrupado**: `begin_undo_group`, `end_undo_group`. Atomicidad en acciones compuestas del co-piloto. Test E2E PASÓ.
- **Dirección Creativa (Épica A, Rebanada 1)**:
  - `cadencia/creative/harmony.py` — Motor armónico (escalas, modos, progresión romana→acordes, voicing).
  - `cadencia/creative/composers.py` — Compositores por capa (drums/bass/chords/melody) + humanize.
  - `cadencia/creative/section.py` — Orquestador de secciones desde Style Cards.
  - `cadencia/creative/style_loader.py` — Parser de Style Cards (front-matter YAML + validación).
  - `cadencia/styles/reggaeton_feid.md` — Style Card del faro "Nieve" (Feid).
  - `cadencia/styles/schema.md` — Esquema de Style Card documentado.
  - 22 tests unitarios del motor creativo.

### Changed
- `MCP_Server/server.py`: 141 tools total (+7 nuevas de L7/L2/L5 + 3 de Dirección Creativa).
- `docs/mcp-limitations.md`: L2/L5/L7/L8 actualizados con resultados E2E.
- `docs/backlog-hu.md`: HU-B1/B3/B4 cerradas, HU-B2 (L8) marcada como límite duro.

### Fixed
- L8 verificado como límite de plataforma (Follow Actions no expuestas en LOM Live 12.3). Código dejado honesto con `{"supported": false}`.

### Known Limitations
- L8 (Follow Actions) — límite duro de Live 12 LOM. Mitigado por L7 (Arrangement).

## [0.1.0] — 2026-06-14 — Sprint 1: Capacidad técnica

### Added
- **L1 — Racks anidados**: `get_device_tree`, `get_nested_device_parameters`, `set_nested_device_parameter`. Acceso a parámetros en cadenas de racks (Glide del 808). Test E2E PASÓ.
- **L4 — Generadores de género**: `MCP_Server/genre_patterns.py` (drill/trap/boombap) con contrato `_compose(profile, rng, spice)`. 3 tools + unit tests + E2E PASÓ.
- **L6 — Master/Returns**: `_resolve_track()` con índice especial (-1=master, ≤-2=returns). Carga y parametrización de devices en master. Test E2E PASÓ.
- 134 tools MCP totales (+3 de L1, +3 de L4).

### Fixed
- Compatibilidad Live 12.3: APIs de notas deprecadas (`set_notes`/`get_notes`) parcheadas con `add_new_notes`/`get_notes_extended`.
- Normalización de estilos (`hip_hop`→`hiphop`) en `generate_drum_pattern`.
- `FastMCP(description=...)` → `instructions=` (SDK mcp 1.27).
- `_load_browser_item` y `load_item_to_track` ahora soportan master/returns.

## [0.0.1] — 2026-06-11 — Sprint 0: Spike & validación

### Added
- Investigación de 6 repositorios MCP de Ableton → elegido `jpoindexter/ableton-mcp`.
- Spike técnico completado: loop lenguaje natural → MCP → Ableton → relectura (~1s latencia). Decisión: GO.
- REST API validada (FastAPI, puerto 8000).
- `.mcp.json` del proyecto para Claude Code CLI.
- 128 tools MCP funcionales tras parches de compatibilidad.
- Cadencia_Charter.md — Charter completo del producto.
- docs/: backlog-hu.md, mcp-limitations.md, spike-results.md.

### Fixed
- `generate_drum_pattern` colgaba por diálogo modal de Live 12 (APIs deprecadas). Parche con helpers `_compat_*`.
- `uvx ableton-mcp` instalaba paquete equivocado (ahujasid v1.2.0 en PyPI). Config apunta al .venv local.

---

Formato basado en [Keep a Changelog](https://keepachangelog.com/) v1.1.0.
