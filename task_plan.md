# Plan — Cadencia Sprint 2

**Specs:** `docs/superpowers/specs/2026-06-13-cadencia-direccion-creativa-design.md` (Parte 2)
**Backlog:** `docs/backlog-hu.md` · **Limitaciones:** `docs/mcp-limitations.md`
**Sprint 1 (L1+L6+L4):** ✅ cerrado — ver `progress.md`.

**Objetivo del Sprint 2 (en dos partes, decisión del usuario 2026-06-15):**
1. **PARTE 1 — Cerrar las limitaciones técnicas restantes** (Épica B): L7, L8, L2, L5. Empezando por **L7 (Arrangement)**, el cuello de botella para terminar canciones.
2. **PARTE 2 — Dirección Creativa** (Épica A): Style Cards + Brief + Motor de Variación + system prompt (anti-genérico).

**Criterio de éxito global:** armar y exportar una canción completa (estructura intro/verso/coro/drop) **100% por código**, y que dos seeds del mismo estilo den beats audiblemente distintos.

---

## Estado general

| Fase | Nombre | Épica | Estado |
|------|--------|-------|--------|
| 0 | Grounding del código (arrangement API en LOM/Remote Script) | B | ✅ completo |
| 1 | **L7 — clips de Arrangement por código** | B (HU-B1) | ✅ COMPLETA (test E2E PASÓ 2026-06-15) |
| 2 | L8 — Follow Actions | B (HU-B2) | 🚫 LÍMITE DURO (no expuesto en LOM Live 12; verificado 2026-06-15) — L7 cubre la necesidad |
| 3 | L2 — fuente de sidechain | B (HU-B3) | ✅ RESUELTA (sidechain routing por código; test E2E PASÓ 2026-06-15) |
| 4 | L5 — undo agrupado | B (HU-B4) | ✅ RESUELTA (tools funcionan; default ya agrupa solo-MCP; verificado 2026-06-15) |
| 5 | Dirección Creativa (Style Cards, Brief, Variación, system prompt) | A | ⬜ pendiente |
| 6 | Tests + regresión + docs | — | ⬜ pendiente |

**Recordatorio de despliegue (Remote Script):** editar repo → copiar a las DOS rutas
(`%APPDATA%\Ableton\Live 12.3\Preferences\User Remote Scripts\AbletonMCP\` y
`C:\ProgramData\Ableton\Live 12 Suite\Resources\MIDI Remote Scripts\AbletonMCP\`) → **reiniciar Ableton**.
Las tools de server-only (Épica A) iteran rápido (solo reiniciar el MCP server).

---

## Fase 0 — Grounding del código

**Objetivo:** Entender cómo el LOM y el Remote Script exponen el Arrangement antes de tocar nada.

### Tareas
- [ ] En `AbletonMCP_Remote_Script/__init__.py`: localizar el dispatch y cómo se crean clips hoy (Session: `clip_slot.create_clip`).
- [ ] Investigar API de Arrangement en el LOM: `Track.create_midi_clip(start, length)` / `duplicate_clip_to_arrangement`, `Clip.start_marker/end_marker`, fades, `Song.delete_clip`/borrado de arrangement.
- [ ] Confirmar cómo leer los clips de arrangement (`track.arrangement_clips`) para salir del "punto ciego" (L7).
- [ ] Confirmar API de Follow Actions (`Clip.follow_action_*`), routing de sidechain (device), y `Song.begin_undo_step/end_undo_step`.

### Criterio de completado
Documentar en `findings.md` los métodos exactos del LOM para cada limitación (con nº de línea donde aplican en el Remote Script).

---

## Fase 1 — L7: clips de Arrangement por código 🔴

**Objetivo:** Armar la estructura en la timeline sin grabación en vivo.

### Tareas
- [x] `create_arrangement_clip(track_index, clip_index, start_time)` — duplica un clip de Session a la timeline (`duplicate_clip_to_arrangement`).
- [x] `clear_arrangement(track_index?|-1=all)` — limpiar la timeline (resetear el desastre de tomas).
- [x] `get_arrangement_clips(track_index)` — leer qué hay (matar el punto ciego).
- [ ] (diferido) `move/split/duplicate_arrangement_clip`, `set_clip_fades` — no necesarios para armar estructura; abrir si hacen falta.
- [x] Tools en `server.py` + command types + despliegue a las 2 rutas. **Falta: reinicio Ableton + test E2E.**

### Criterio de completado ✅
Construir Intro→Verso→Coro→Drop por código (sin mouse) y que `get_arrangement_clips` lo confirme. **CUMPLIDO** (2026-06-15): en el proyecto reggaetón se limpiaron 80 clips de tomas viejas (`clear_arrangement -1`) y se armaron 22 clips en posiciones exactas (drums/perc 0..56 cada 8b, bass/pluck 16/32/48); `get_arrangement_clips` confirmó todo sin decimales basura.

### Riesgos / gotchas
- Si el LOM no expone creación directa de clips de arrangement (solo grabación/duplicación), fallback: `duplicate_clip_to_arrangement` desde Session + reubicar. Protocolo de 3 fallos.

---

## Fase 2 — L8: Follow Actions 🚫 LÍMITE DURO DE PLATAFORMA

**VEREDICTO (2026-06-15):** Las Follow Actions **NO están expuestas en el LOM de Live 12.3**. Verificado empíricamente: `get_clip_follow_action` devuelve `{}` (los atributos `follow_action_a/b/chance/time` no existen, `hasattr`=False) y `set` no cambia nada real (falso "success"). Confirmado contra context7: la lista completa de propiedades del Clip en el LOM no incluye `follow_action`. Ableton las dejó solo-UI al rediseñarlas (Live 11). **No se arregla en nuestro código.**

### Tareas (cerradas)
- [x] Exponer `get/set_clip_follow_action` en `server.py` (el Remote Script ya las tenía).
- [x] Test E2E → reveló que el LOM no lo soporta en Live 12.
- [x] Dejar el código **honesto**: ambos métodos detectan la ausencia de atributos y devuelven `{"supported": false, "reason": ...}` en vez de `{}`/falso-éxito. Redeployado a las 2 rutas (toma efecto al próximo reinicio de Ableton).

### Resolución
**L7 cubre la necesidad real** (reproducción continua = armar la canción en el Arrangement y darle play). L8 queda documentada como límite duro (como L3). Reabrir solo si una futura versión de Live expone Follow Actions en el LOM.

---

## Fase 3 — L2: fuente de sidechain ✅ RESUELTA

**VEREDICTO (2026-06-15):** ¡VIABLE! El `CompressorDevice` SÍ expone el routing de sidechain en Live 12 (confirmado con context7 + empírico): `input_routing_type` (read/write = "Audio From"), `available_input_routing_types`, `input_routing_channel` (Pre/Post FX), `available_input_routing_channels`.

### Tareas (cerradas)
- [x] `get_sidechain_routing(track, device)` — lee fuente + canal actuales y las listas disponibles.
- [x] `set_sidechain_source(track, device, source, channel?, enable=True)` — setea el "Audio From" (matchea por display_name), opcionalmente el canal, y enciende `S/C On`. Reusa `_resolve_track` (L6). Guarda `hasattr` → `{"supported": false}` en devices no-compresor.
- [x] Gotcha resuelto: los objetos de routing de Live 12.3 exponen `display_name` pero NO `identifier` → `getattr` defensivo.

### Criterio de completado ✅
**CUMPLIDO:** test E2E en Live 12.3 — Compressor en pista "Bass SC", fuente cambiada No Input→3-Audio→4-Audio con canal Pre FX, `S/C On` encendido, todo confirmado por re-lectura. (Nota: una pista MIDI sin instrumento no aparece como fuente válida — no produce audio; comportamiento correcto.)

---

## Fase 4 — L5: undo agrupado

### Tareas
- [ ] `begin_undo_group` / `end_undo_group` envolviendo `Song.begin_undo_step()/end_undo_step()`.
- [ ] Que las tools compuestas (ej. generadores) puedan agrupar sus sub-acciones.

### Criterio de completado
Una acción compuesta del co-piloto se deshace con **un solo Ctrl+Z**.

---

## Fase 5 — Dirección Creativa (Épica A)

**Spec completo:** `docs/superpowers/specs/2026-06-13-cadencia-direccion-creativa-design.md`.

### Tareas (resumen — ver spec)
- [ ] Esquema de Style Card + biblioteca `cadencia/styles/*.md` (drill, trap, boombap, reggaeton).
- [ ] `style_loader.py` (parser MD+YAML → perfil).
- [ ] `midi_reference.py` (`mido`) — extrae progresión/ritmo de un `.mid`.
- [ ] `brief.py` (Ensamblador) + `variation.py` (Motor de Variación: seed + spice + rangos).
- [ ] Conectar L4 (`_compose(profile, rng, spice)`) al Brief sin reescribir generadores.
- [ ] `cadencia/prompts/system_prompt.md` (comportamiento de proceso creativo).

### Criterio de completado
Cargar `reggaeton.md` y producir dembow idiomático sin tocar código; 2 seeds → 2 beats distintos; subir chispa = más audaz.

---

## Fase 6 — Tests + regresión + docs

### Tareas
- [ ] Subcomandos de `spike_client.py`: `t-l7`, `t-l8`, `t-l2`, `t-l5` + tests de variación/reproducibilidad (Épica A).
- [ ] Regresión: `t1`–`t6`, `t-l1/l4/l6` siguen en PASS.
- [ ] Actualizar `docs/mcp-limitations.md` (marcar L7/L8/L2/L5 según resultado), `docs/backlog-hu.md` y `progress.md`.

---

## Errores encontrados (registrar durante la ejecución)

| Error | Fase | Intentos | Solución |
|-------|------|----------|----------|
| — | — | — | — |
