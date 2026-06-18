# Progress — Cadencia Sprint 0

## Sesión 2026-06-11

### Completado

- [x] Brainstorming y definición de la visión del producto (co-piloto activo, no tutor Socrático)
- [x] Investigación de 6 repositorios MCP de Ableton — elegido `jpoindexter/ableton-mcp`
- [x] Validación del entorno local (Python 3.12, git, Claude Desktop Windows Store)
- [x] Spec de diseño escrita: `docs/superpowers/specs/2026-06-11-cadencia-sprint0-design.md`
- [x] Code review del spec — 10 hallazgos encontrados y corregidos (v1.1)
- [x] Archivos de planificación creados: `task_plan.md`, `findings.md`, `progress.md`
- [x] Charter `Cadencia_Charter.md` reescrito de tutor Socrático (solo-lectura) a co-piloto activo

### Spike ejecutado (2026-06-11, sesión 2)

- [x] Fase 0: uv 0.11.21 instalado + ExecutionPolicy RemoteSigned
- [x] Fase 1: repo clonado (commit fa4f9ec) + .venv + `pip install -e ".[rest]"` → 128 tools MCP
- [x] Fase 2 (revisada): **Remote Script** instalado (no M4L — ver findings) y habilitado como Control Surface; puerto 9877 LISTENING
- [x] Fase 3: `claude_desktop_config.json` configurado apuntando al exe del .venv local (NO uvx — trampa de PyPI) — **pendiente reiniciar Claude Desktop**
- [x] Fase 4: los 6 tests del spike **PASAN** (ver tabla)
- [x] Fase 5: `docs/spike-results.md` completado — **decisión: GO** ✅
- [x] Bonus: REST API validada en vivo (puerto 8000, /health y /api/session responden)
- [x] `.mcp.json` del proyecto creado (Claude Code CLI ya puede usar el server)

### Pendiente (Sprint 1)

- [ ] Reiniciar Claude Desktop y verificar que las tools de Ableton aparecen
- [ ] System prompt del co-piloto narrador (`cadencia/prompts/system_prompt.md`)
- [ ] Lección "Mi primer beat" (`cadencia/curriculum/`)
- [ ] Tools pedagógicas (`describe_state_for_beginner`, `explain_last_action`, `suggest_next_step`)
- [ ] Probar el bucle completo con 1 persona real
- [ ] (Opcional) PR upstream con el parche de compatibilidad Live 12

---

## Registro de tests del spike

| Test | Resultado | Latencia | Notas |
|------|-----------|----------|-------|
| T1: Lectura de estado | **PASS** | 0.87 s | 4 pistas, tempo 120 — estado real |
| T2: Escritura básica | **PASS** | 2.1 s | Pista "Bajo" creada y renombrada |
| T3: Acción compuesta | **PASS** | 5.2 s (≈1 s/sub-acción) | tempo 90 + Drums + clip + 12 notas hip-hop |
| T4: Co-edición | **PASS** | 0.87 s | Kick movido a mano 0.0→0.25 detectado al releer |
| T5: Latencia promedio | **PASS** | ~1.0 s/comando | Objetivo ≤ 3 s superado con margen |
| T6: Multi-cliente (CLI) | **PASS** | — | `claude -p` + `.mcp.json` → `tracks=6 tempo=90` |

---

## Errores encontrados durante el spike

| Error | Fase | Intentos | Solución |
|-------|------|----------|----------|
| `FastMCP.__init__() unexpected keyword 'description'` | 1 | 1 | `description=` → `instructions=` en `MCP_Server/server.py` (SDK mcp 1.27 renombró el parámetro) |
| `generate_drum_pattern` cuelga ("No data received", 15 s) | 4 | 3 | Causa raíz: APIs de notas deprecadas desde Live 11 + diálogo modal de Live 12 que bloquea el main thread. Parche `_compat_*` con `add_new_notes`/`get_notes_extended`/`remove_notes_extended` en el Remote Script |
| Cambios del script no se aplican al recargar la superficie de control | 4 | 1 | Python cachea el módulo: hay que **reiniciar Ableton** para recargar el Remote Script |
| Estilo `hip_hop` caía al patrón aleatorio | 4 | 1 | El Remote Script esperaba `hiphop`; normalización agregada |
| `uvx ableton-mcp` instalaría el paquete equivocado | 3 | 0 (detectado antes) | PyPI `ableton-mcp` = ahujasid v1.2.0 (16 tools). Config apunta al exe del `.venv` local |

---

## Sesión de producción real — Beat de Drill (2026-06-12)

Primera co-producción de verdad con el co-piloto. Validó la visión de Cadencia en uso real
(actuar + narrar + co-editar) y sirvió para internalizar `guia_basica_de_producccion.md`.

### Construido en Ableton (Session View, escena "DRILL — Melancólico")

- **Tempo 140 BPM**, La menor
- **Kick** (pista aislada, 808 Core Kit) — patrón sincopado
- **Drill Drums** (808 Core Kit) — caja desplazada al tiempo 4 (firma del drill), rolls de tresillos en hats
- **808 Bass** (808 Pure) — progresión A → F → G → Em con run deslizado, sub monofonizado (Utility Bass Mono)
- **Melody Bell** (Bell Plate Long / Collision) — frase melancólica en Am + Reverb 32% + paso-altos 230 Hz
- **Mezcla low-end**: kick aislado → compresor sidechain en el 808 (S/C On por código; fuente "Kick" = clic manual), balance de niveles

### Limitaciones del MCP encontradas → documentadas en `docs/mcp-limitations.md`

- L1 Params en racks anidados (Glide del 808 inaccesible) — **alta prioridad, PR upstream**
- L2 Routing de sidechain (fuente manual)
- L3 Audio/Preferencias globales fuera del LOM (salida Bluetooth) — límite duro
- L4 `generate_drum_pattern` sin estilo drill/trap/boombap — **tool propia de Cadencia**
- L5 Undo no agrupado en acciones compuestas

### Pasos manuales pendientes del usuario (no alcanzables por MCP)

- [ ] Activar Glide en el sinte interno del 808 Pure (para que suene el slide)
- [ ] Elegir "Kick" como fuente del sidechain en el compresor del 808 + ajustar threshold

---

## Sesión 2026-06-14 — Planificación Sprint 1 + Sprint 2

Vía `/brainstorming` se definió el alcance de Sprint 1 y surgió un nuevo tema para Sprint 2.

### Decisiones de Sprint 1 (CAPACIDAD TÉCNICA PRIMERO)
- Alcance = **L1 + L6 + L4**. L5/L2 → Sprint 2. L3 = límite duro. **Parche local, SIN PR upstream.**
- Arquitectura de cada fix decidida (ver spec): L6 índice especial `_resolve_track`; L1 ruta de
  dispositivo `_resolve_device`; L4 en el server con `seed`/`spice` + contrato `_compose(profile, rng, spice)`.
- Spec: `docs/superpowers/specs/2026-06-13-cadencia-sprint1-design.md`.
- `task_plan.md` reescrito de Sprint 0 → Sprint 1 (5 fases).

### Tema de Sprint 2: DIRECCIÓN CREATIVA & REFERENCIAS
- Disparador: los beats salen genéricos / mismo sonido. Causa raíz priorizada = falta de dirección creativa.
- Modelo híbrido + **Brief Creativo** (Style Card + MIDI + brief + dial de CHISPA 0–3).
- Modos de referencia v1 = Style Cards (markdown) + MIDI; audio diferido (no se "escucha", solo features).
- L4 de Sprint 1 nace con el gancho forward-compat para no ser descartable.
- Spec: `docs/superpowers/specs/2026-06-13-cadencia-direccion-creativa-design.md`.

### Ejecución Sprint 1 (2026-06-14)

**Fase 1 — L4 (generadores de género): COMPLETA y verificada E2E.**
- Nuevo módulo puro `ableton-mcp/MCP_Server/genre_patterns.py` (drill/trap/boombap, contrato `_compose(profile, rng, spice)`, seed+spice).
- 3 tools en `server.py`: `generate_drill/trap/boombap_pattern`. Total tools 128 → 131.
- Unit tests (pure): determinismo ✓, variación por seed ✓, firma drill ✓, spice creciente ✓, error género no soportado ✓.
- **E2E contra Ableton vivo** (`spike_client.py t-l4`): drill 30 notas, caja en [2.0, 7.0] → desplazada al tiempo 4 ✓. Latencia generate ~2s. (Quedó pista "L4-test" en la sesión.)

**Fase 2 — L6 (master/returns): código completo, compila.**
- Helper `_resolve_track` (-1=master, ≤-2=returns) inyectado en `_load_instrument_or_effect`, `_get_device_parameters`, `_set_device_parameter`, `_toggle_device`, `_get_track_info` (este con getattr para master sin clip_slots).
- Docstrings de las tools en `server.py` documentan la convención de índice especial.

**Fase 3 — L1 (racks anidados): código completo, compila.**
- `_resolve_device(track, path)` (ruta impar), `_build_device_node`, `_get_device_tree`, `_get_nested_device_parameters`, `_set_nested_device_parameter`.
- Command types registrados (dispatch + lista de modificantes). 3 tools nuevas en `server.py`. Total 131 → 134.

**Deploy:** Remote Script copiado a las DOS carpetas de Ableton (User Remote Scripts + ProgramData), tamaños coinciden.

### Bug encontrado al probar L6 (2026-06-14)
- `load_instrument_or_effect` (tool) manda el comando **`load_browser_item`** → ejecuta `_load_browser_item` (método distinto, con su propia validación de track). Faltaba `_resolve_track` ahí → "Track index out of range" al cargar en master. **Arreglado** (también arregla `load_item_to_track`). Re-desplegado a las 2 carpetas. **Requiere otro reinicio de Ableton.**

### Code-review (high effort, inline) — 4 hallazgos, 3 arreglados
1. 🟠 Rolls de tresillos desbordaban el fin de compás (drill b=3.5→4.17, trap b=3.75→4.08). **Fix:** el roll solo entra si `b+span <= 4`. Verificado: 0 desbordes en 3 géneros × 2 lengths × 20 seeds × 4 spices.
2. 🟡 Boom-bap hats eran corcheas, no "semicorcheas". **Fix:** `range(16)` paso 0.25.
3. 🟡 `_generate_genre_pattern` tragaba todos los errores de `create_clip`. **Fix:** re-lanza salvo "already has a clip".
4. ⚪ Boom-bap varía velocity aun con spice=0 (intencional/musical) — documentado, sin cambio.

### Verificación de APIs del LOM (context7 caído → docs oficiales)
- context7 desconectado esta sesión (no se puede reiniciar desde el agente). Config sana: `npx -y @upstash/context7-mcp`, arranca v3.2.1. Reconexión = a nivel cliente Claude Code (/mcp o reiniciar Claude Code).
- Verificado contra LOM oficial + código probado del repo: `RackDevice.chains`/`can_have_chains`, `Chain.devices`, `Track.devices`, `Song.master_track`/`return_tracks`, `DeviceParameter.*`. Mis supuestos de L1/L6 son correctos.
- Cambio aplicado: `_resolve_device`/`_build_device_node` usan `can_have_chains` (atributo documentado) en vez de `hasattr(.,"chains")`. Re-desplegado (este deploy ya incluye TAMBIÉN el fix de `_load_browser_item`).

### ✅ Verificación E2E final (2026-06-14, tras reinicio de Ableton)
- **L6:** Glue Compressor cargado en el Master (`-1`) por MCP; leídos 17 params; seteados Dry/Wet→0.7 y Attack→2.0. PASS.
- **L1:** `get_device_tree` del 808 Core Kit mostró toda la jerarquía (DrumGroup → 16 pads → InstrumentRack → Simpler). `get_nested_device_parameters` ruta `0/0/0/0/0` (58 params, incluido Glide). `set_nested_device_parameter` activó **Glide Mode → 1.0** (re-lectura confirma). PASS — es el fallo original de la sesión de drill, resuelto.
- **Regresión:** `t1` (get_session_info) PASS. Las escrituras (create track/clip, add_notes, set_name, load, set_device_param) se ejercitaron en t-l4/t-l6/t-l1.
- **L4:** ya verificado E2E antes (drill, caja en tiempo 4).

### 🎉 SPRINT 1 COMPLETO AL 100% — L1 + L6 + L4 resueltas y verificadas. `docs/mcp-limitations.md` actualizado.

### Artefactos de test en la sesión (pendiente decisión usuario)
- Pista 4 "5-808 Core Kit" (con Glide activado en el Bass Drum) — del test L1.
- Glue Compressor en el Master (Dry/Wet 0.7, Attack 2.0) — del test L6.
- context7 sigue desconectado (reconexión a nivel cliente Claude Code, opcional).

---

## Sesión 2026-06-15 — Producción con Sprint 1 + reorganización de docs + arranque Sprint 2

### Producción real usando las tools del Sprint 1
- Beats producidos dirigiendo en lenguaje natural: **drill UK** (G#m), **G-funk** (Gm), **Isaiah Rashad** (Dm soul/jazz, bajo upright), y **reggaetón "para Will"** (Am, dembow + Compendio).
- ✅ **L1 validado en uso real:** el 808 saturaba por un "Pedal" (overdrive) anidado en el rack "Basic Mello Bass" → apagado con `set_nested_device_parameter` (`0/0/3`). Antes imposible.
- ✅ **L6 validado en uso real:** Glue Compressor + Saturator + Limiter cargados en el **Master por código** (`track_index=-1`) — masterización sin pasos manuales.

### Limitaciones nuevas encontradas → documentadas (Sprint 2)
- **L7 (Arrangement) — CRÍTICA:** la grabación Session→Arrangement por MCP es muy inestable (toggle de record sin estado fiable, `jump_to_time` devuelve valores basura, punto ciego total a los clips del arrangement). Se perdió mucho tiempo; quedó documentada a fondo en `mcp-limitations.md` con la recomendación de **crear clips de arrangement directo** en vez de grabar en vivo.
- **L8 (Follow Actions):** no se pueden setear por MCP (reproducción continua de escenas = manual).

### Reorganización de la documentación
- 3 guías de investigación movidas a **`docs/research/`** (declutter de la raíz).
- Charter renombrado `Cadencia_Sprint0.md` → **`Cadencia_Charter.md`** (+ refs actualizadas en progress y el spec sprint0).
- Creado **`docs/backlog-hu.md`** = backlog único de HU (Épicas 0/1 ✅, B técnicas, A creativa, C pedagógica, D producto).
- **`task_plan.md` rolado a Sprint 2.**

### Sprint 2 arrancado (decisión: limitaciones técnicas PRIMERO)
- Parte 1 = Épica B: **L7 (Arrangement, prioridad)** → L8 → L2 → L5.
- Parte 2 = Épica A: Dirección Creativa (Style Cards + Brief + Variación + system prompt).
- Próximo paso: **Fase 0 (grounding del código del Arrangement en el LOM/Remote Script).**

### Fase 0 + Fase 1 (L7) — código implementado y desplegado (2026-06-15, cont.)
- **Fase 0 (grounding) ✅:** API del LOM confirmada vía context7 (`/websites/cycling74_apiref_lom`): `Track.duplicate_clip_to_arrangement(clip, destination_time)`, `Track.arrangement_clips` (Live 11+), `Track.delete_clip(clip)`. Gaps documentados en `findings.md` (sección Sprint 2 Fase 0).
- **Fase 1 (L7) — código ✅:** en `AbletonMCP_Remote_Script/__init__.py`:
  - 3 command types nuevos en el dispatch: `get_arrangement_clips` (lectura), `create_arrangement_clip` + `clear_arrangement` (en la lista de "modifying commands", main thread).
  - 3 métodos: `_get_arrangement_clips` (lee name/start_time/length/is_midi → mata el punto ciego), `_create_arrangement_clip` (duplica un clip de Session a la timeline en `start_time` beats), `_clear_arrangement` (borra clips; `track_index=-1` = todas).
  - 3 tools FastMCP en `MCP_Server/server.py`: `get_arrangement_clips`, `create_arrangement_clip`, `clear_arrangement`.
  - `py_compile` OK en ambos archivos. Copiado a las 2 rutas de Ableton.
- **Decisión de diseño:** se eligió `duplicate_clip_to_arrangement` (no `create_midi_clip`) porque trae el contenido del clip de Session — ideal para armar estructura a partir de las escenas ya producidas, sin grabación en vivo.
- **PENDIENTE:** usuario reinicia Ableton (cache de módulo) → test E2E `t-l7`: armar Intro→Verso→Coro→Drop por código y confirmarlo con `get_arrangement_clips`.

### Fase 1 (L7) — TEST E2E ✅ PASÓ (2026-06-15)
Validado en vivo en el proyecto reggaetón (Am, 94 BPM, 4 pistas, escenas INTRO/VERSO/CORO/DROP):
- **Lectura (mata el punto ciego):** `get_arrangement_clips` reveló el desastre de la grabación en vivo — 80 clips apilados en posiciones basura (3.88, 40.21, 646.74, hasta 2917 beats). Antes era 100% invisible por MCP.
- **Limpieza:** `clear_arrangement(-1)` borró los 80 clips de una. Verificado `clip_count: 0`.
- **Construcción determinística:** 22 `create_arrangement_clip` armaron la estructura por código (sin grabar, sin mouse):
  - INTRO 0-16 (drums+perc, slot0), VERSO 16-32 (todo, slot1), CORO 32-48 (slot2), DROP 48-64 (slot3).
  - drums/perc en 0,8,16,24,32,40,48,56; bass/pluck en 16,32,48 (fuera del intro).
- **Verificación:** `get_arrangement_clips` confirmó posiciones EXACTAS (cero decimales basura). T0=8, T1=3, T2=3, T3=8 clips.
- **Conclusión:** L7 elimina por completo la dependencia de la grabación Session→Arrangement (inestable). Armar la estructura es ahora 100% reproducible. **HU-B1 cerrada.**
- Próximo: L8 (Follow Actions) — según grounding, casi gratis (el Remote Script ya tiene `set_clip_follow_action`).

### Fase 2 (L8 — Follow Actions) — código (2026-06-15)
- Grounding confirmó que el Remote Script YA tenía `get_clip_follow_action`/`set_clip_follow_action` (dispatch + métodos, con guardas `hasattr`), pero **no estaban expuestos en `server.py`**.
- context7: los docs del LOM no listan claramente `follow_action_*` en Live 12 (lista truncada), pero son get/set de propiedades simples (no diálogos modales como las notas) → riesgo bajo, se valida empíricamente.
- **Aclaración de diseño:** las Follow Actions son **por clip** (las escenas no las tienen en el LOM). El "avance de escena" se logra seteando `next` + `time`=largo de sección en los clips de cada slot, en las 4 pistas, con la misma cuantización.
- Añadidas 2 tools FastMCP en `server.py`: `get_clip_follow_action`, `set_clip_follow_action(action_a/b, chance, time)` (acepta nombres "none/stop/again/previous/next/first/last/any/other/jump"). `py_compile` OK. **No requiere reiniciar Ableton** (el Remote Script ya estaba desplegado con L7); solo recargar el MCP server.
- PENDIENTE: test E2E tras recargar MCP — leer+setear+releer una follow action en Live 12 sin colgar el bridge, y encadenar las escenas.

### Fase 2 (L8 — Follow Actions) — VEREDICTO: LÍMITE DURO DE PLATAFORMA (2026-06-15)
- Tools `get/set_clip_follow_action` expuestas en `server.py` y testeadas en vivo (set vacío + 3 clips MIDI de prueba en un set en blanco).
- **Resultado:** `get_clip_follow_action` → `{}` (los atributos `follow_action_a/b/chance/time` NO existen en el Clip de Live 12.3, `hasattr`=False). `set` reportaba un falso "success" pero no cambiaba nada (re-lectura seguía `{}`).
- **context7** confirmó: la lista completa de propiedades del `Clip` en el LOM no incluye `follow_action` (sí `launch_mode`, `launch_quantization`, `legato`). Ableton dejó las Follow Actions solo-UI al rediseñarlas en Live 11.
- **Conclusión:** L8 no es viable por MCP en Live 12 — límite de plataforma, como L3. **L7 ya cubre la necesidad** (reproducción continua = canción armada en Arrangement + play).
- **Código dejado honesto:** ambos métodos del Remote Script ahora devuelven `{"supported": false, "reason": ...}` cuando faltan los atributos (en vez de `{}`/falso-éxito); docstrings de las tools lo advierten. Redeployado a las 2 rutas (efecto al próximo reinicio de Ableton). Set de prueba limpiado (pista MIDI borrada).
- **Siguiente:** L2 (fuente de sidechain) y L5 (undo agrupado), luego Épica A (Dirección Creativa).

### Fase 4 (L5 — Undo agrupado) — código (2026-06-15)
- Remote Script: nuevos command types `begin_undo_step`/`end_undo_step` (lista de modificantes + dispatch) y métodos `_begin_undo_step`/`_end_undo_step` que envuelven `Song.begin_undo_step()`/`Song.end_undo_step()` (API de Control Surface; no está en los docs M4L pero sí en la API Python de Remote Scripts). Guarda `hasattr` → si la versión de Live no lo expone, devuelve `{"supported": false}`.
- server.py: tools `begin_undo_group` / `end_undo_group` (envuelven acciones compuestas → un solo Ctrl+Z). `py_compile` OK, desplegado a las 2 rutas.
- PENDIENTE: reinicio de Ableton (cambió el Remote Script) + recarga MCP, luego test E2E: begin → varios cambios → end → un solo undo revierte todo.

### Fase 4 (L5 — Undo agrupado) — TEST E2E ✅ + hallazgo (2026-06-15)
- `begin_undo_group` → NO devuelve `supported:false` → **`Song.begin_undo_step()` existe en Live 12.3**. 3 cambios de tempo envueltos (130/140/150) + 1 undo → volvió a 120 (un solo paso). ✅
- **Hallazgo (matiz):** la prueba de contraste reveló que en sesión **solo-MCP** los cambios LiveAPI **ya se agrupan por defecto** en un único paso de undo, incluso operaciones heterogéneas (tempo + crear pista) separadas en el tiempo → un undo las revierte juntas. Es el comportamiento de Live para un Control Surface (los cambios se acumulan hasta una interacción de GUI). Por eso el temor original ("muchos Ctrl+Z") no se materializa en flujo solo-MCP.
- **Valor real del agrupado explícito:** co-producción — si el usuario toca la GUI entre sub-acciones del AI, `begin/end_undo_group` mantiene la acción compuesta atómica. Buena práctica: envolver multi-comando (armar Arrangement, ediciones largas).
- Set de prueba restaurado (120 BPM, 4 pistas). **Épica B casi cerrada: solo queda L2 (sidechain).**

### Fase 3 (L2 — fuente de sidechain) — código (2026-06-15) — ¡VIABLE!
- **Sorpresa positiva:** la predicción pesimista (límite duro) era INCORRECTA. context7 confirmó que `CompressorDevice` SÍ expone el routing de sidechain en Live 12: `input_routing_type` (read/write = "Audio From"), `available_input_routing_types`, `input_routing_channel`, `available_input_routing_channels` (cada uno con display_name + identifier).
- Inspección empírica: el Compressor (clase `Compressor2`) expone 23 params incl. `S/C On` (idx 20), `S/C Gain`, `S/C Mix`, S/C EQ. La FUENTE no es un param, pero SÍ es una propiedad del device (`input_routing_type`).
- **Implementado:** Remote Script `_get_sidechain_routing` + `_set_sidechain_source(source, channel?, enable=True)` (matchea por display_name/identifier; enciende S/C On). Command types `get_sidechain_routing` (lectura) + `set_sidechain_source` (modificante). Tools en `server.py`. Reusa `_resolve_track` (L6 → soporta master/returns). Guarda `hasattr(device,'input_routing_type')` → si no es Compressor/Gate devuelve `{"supported": false}`.
- `py_compile` OK, desplegado a las 2 rutas. Compressor de prueba dejado en track 0.
- PENDIENTE: reinicio Ableton (Remote Script cambió) + recarga MCP, luego test E2E: leer routing → setear fuente a otra pista → releer y confirmar.

### Fase 3 (L2 — fuente de sidechain) — TEST E2E ✅ PASÓ (2026-06-15) — ÉPICA B COMPLETA
- Test en Live 12.3: Compressor cargado en pista "Bass SC".
- `get_sidechain_routing` → fuente "No Input", disponibles [3-Audio, 4-Audio, A-Reverb, B-Delay, Main, No Input]. (La pista MIDI "Kick" sin instrumento NO aparece — no produce audio; comportamiento correcto.)
- `set_sidechain_source(source="3-Audio")` → re-lectura confirma fuente=3-Audio, canal=Post FX, S/C On=True. ✅
- `set_sidechain_source(source="4-Audio", channel="Pre FX")` → re-lectura confirma fuente=4-Audio, canal=Pre FX. ✅ (canal también seteable)
- Fix aplicado: objetos de routing de Live 12.3 exponen `display_name` pero NO `identifier` → `getattr` defensivo (requirió 1 redeploy + reinicio extra).
- Compressor de prueba borrado. **HU-B3 cerrada.**

## 🏁 ÉPICA B (limitaciones técnicas) — CERRADA (2026-06-15)
- **L7 ✅** Arrangement por código (3 tools) — test E2E PASÓ.
- **L5 ✅** Undo agrupado (2 tools) — funciona; matiz: default solo-MCP ya agrupa; valor en co-producción.
- **L2 ✅** Sidechain routing (2 tools) — ¡viable! test E2E PASÓ.
- **L8 🚫** Follow Actions — LÍMITE DURO (no expuesto en LOM Live 12); mitigado por L7.
- Total tools: 134 (Sprint 1) → ~141 (Sprint 2 Épica B). Resultado: 3 de 4 limitaciones RESUELTAS, 1 confirmada como límite de plataforma.
- **Siguiente: ÉPICA A — Dirección Creativa** (Style Cards + Brief + Motor de Variación + system prompt anti-genérico). Spec: `docs/superpowers/specs/2026-06-13-cadencia-direccion-creativa-design.md`.

## ÉPICA A — Rebanada 1 (Reggaetón Feid) — código completo (2026-06-15)
Plan: `docs/superpowers/plans/2026-06-15-epica-a-rebanada-1-reggaeton-feid.md`. Tasks 0–13 hechas con TDD; Task 14 (E2E vivo) pendiente.
- **Tasks 0–13 ✅** — 22 tests unit verdes + integración `t-creative` OK.
  - `cadencia/creative/harmony.py` — motor armónico (escalas/modos, progresión romana→acordes, voicing). 6 tests.
  - `cadencia/styles/reggaeton_feid.md` + `schema.md` — Style Card del faro "Nieve" (D#m, 120 BPM, dembow tech-house, licks de campana).
  - `cadencia/creative/style_loader.py` — parser front-matter YAML + validación + fallback. 4 tests.
  - `cadencia/creative/composers.py` — compose_drums/bass/chords/melody (enfoque C: lick-firma anclado al tono) + humanize (swing/jitter emulados). 9 tests.
  - `cadencia/creative/section.py` — generate_section orquesta capas activas por sección leyendo `estructura`. 3 tests.
  - `MCP_Server/server.py` — tools `list_style_cards` / `get_style_card` / `generate_section` (importa `cadencia` vía sys.path; verificado que el módulo importa y expone las 3 tools).
  - `cadencia/spike/spike_client.py` — subcomando `t-creative` (pipeline puro sin Ableton): verso = drums 256 / bass 32 / chords 192 / melody 16 notas.
  - Deps nuevas en el `.venv`: `pytest`, `pyyaml`.
  - Fix durante ejecución: test de `humanize` asumía downbeat intacto, pero el jitter mueve todas las notas (comportamiento correcto) → test reescrito para aislar swing (perfil controlado) de reproducibilidad (card real).
- **Task 14 (E2E vivo) PENDIENTE:** requiere recargar el MCP server (reiniciar Claude Code, server.py cambió) — NO requiere reiniciar Ableton (no se tocó el Remote Script). Luego: generar las 4 secciones, buscar instrumentos por `paleta_sonido`, montar escenas, aplicar mezcla L1/L2, armar estructura con L7, y escuchar.
