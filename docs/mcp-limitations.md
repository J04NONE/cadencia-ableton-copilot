# Limitaciones del MCP de Ableton — descubiertas en uso real

> Registro de las limitaciones que encontramos produciendo de verdad con el co-piloto
> (sesión de drill, 2026-06-12). Cada una incluye **por qué pasa**, el **workaround manual
> actual**, y la **solución futura** propuesta para Sprint 1+.

Repo base: `jpoindexter/ableton-mcp` (Remote Script + MCP server, 128 tools).

---

## L1 — Parámetros de dispositivos anidados dentro de Racks (CRÍTICA)

> ✅ **RESUELTA (Sprint 1, 2026-06-14).** `_resolve_device(track, "d/c/d/...")` recorre
> `device.chains[].devices[]`; tools `get_device_tree`, `get_nested_device_parameters`,
> `set_nested_device_parameter`. **Verificado E2E:** se activó el Glide Mode del Simpler anidado
> del 808 (ruta `0/0/0/0/0`, param 9 → 1.0) por MCP. Detección de rack vía `can_have_chains`.

**Síntoma:** No se pudo activar el **Glide/portamento** del 808 (rack "808 Pure"), necesario para los slides del drill. `set_device_parameter` solo ve los macros del rack, no el sintetizador interno.

**Por qué pasa:** El Remote Script enumera `track.devices` (nivel superior) y sus `parameters`. Los dispositivos dentro de las cadenas de un Instrument/Drum Rack (`rack.chains[].devices[]`) no se recorren. El Glide vive en el sinte anidado, invisible para el MCP.

**Workaround manual actual:** Abrir el rack en Ableton, desplegar la cadena, activar el parámetro a mano. (O mapear el parámetro a un Macro del rack manualmente, y luego sí controlarlo por MCP.)

**Solución futura (Sprint 1):**
- Extender el Remote Script para recorrer recursivamente `rack.chains[].devices[]`.
- Agregar tools `get_nested_device_parameters` / `set_nested_device_parameter` que acepten una *ruta de dispositivo* (ej. `track=6/device=0/chain=0/device=0`).
- Candidato a **PR upstream** a jpoindexter.

**Impacto:** Alto. Muchos sonidos pro viven en racks (los presets `.adg`/`.adv` casi siempre son racks). Sin esto, gran parte del diseño de sonido queda fuera del alcance del co-piloto.

---

## L2 — Routing del sidechain (fuente "Audio From") — ✅ RESUELTA (Sprint 2, 2026-06-15)

> ✅ **RESUELTA.** ¡La predicción pesimista era incorrecta! El `CompressorDevice` **SÍ expone el
> routing de sidechain** en el LOM de Live 12. Tools `get_sidechain_routing` / `set_sidechain_source`.
> **Verificado E2E:** fuente cambiada por código (No Input→3-Audio→4-Audio), canal Pre/Post FX, y `S/C On` encendido.

**Síntoma original:** El compresor exponía el toggle `S/C On` (activable por código) pero se creía que **no la fuente** del sidechain.

**Hallazgo (context7 + empírico):** El `CompressorDevice` (clase `Compressor2`) expone como **propiedades del device** (no parámetros): `input_routing_type` (read/write = el dropdown "Audio From"), `available_input_routing_types`, `input_routing_channel` (Pre FX / Post FX / Post Mixer), `available_input_routing_channels`. Cada objeto de routing tiene `display_name` (en Live 12.3 NO tiene `identifier` → usar `getattr` defensivo).

**Solución implementada:**
- `get_sidechain_routing(track, device)` — fuente y canal actuales + listas disponibles.
- `set_sidechain_source(track, device, source, channel?, enable=True)` — setea "Audio From" (match por display_name), opcional el canal, y enciende `S/C On`. Reusa `_resolve_track` (L6 → master/returns). `hasattr` guard → `{"supported": false}` en devices que no son Compressor/Gate.
- **Gotcha de fidelidad:** una pista MIDI sin instrumento NO aparece como fuente (no produce audio) — correcto.

**Impacto:** **Resuelto.** El pumping/ducking clásico (apuntar el sidechain del bajo/808 al Kick) es ahora 100% por código.

---

## L3 — Configuración de audio / Preferencias globales (LÍMITE DURO)

**Síntoma:** No se pudo cambiar el **dispositivo de salida de audio** al conectar audífonos Bluetooth.

**Por qué pasa:** El Live Object Model controla el *set* (la canción), no las *Preferencias de la aplicación*. El driver y el dispositivo de audio son ajustes a nivel app, fuera del alcance del LOM por diseño.

**Workaround manual actual:** Options → Preferences → Audio → Driver Type / Audio Output Device. (Para Bluetooth: usar driver MME/DirectX, no ASIO; aceptar latencia alta.)

**Solución futura:** Probablemente **no resoluble** vía MCP/LOM. Opciones teóricas (fuera de alcance): automatización a nivel SO. Se documenta como frontera del sistema.

**Impacto:** Bajo. Es configuración puntual de entorno, no de producción continua.

---

## L4 — `generate_drum_pattern` sin estilo "drill" (ni trap/boom-bap)

> ✅ **RESUELTA (Sprint 1, 2026-06-14).** Módulo `MCP_Server/genre_patterns.py` (lógica pura) +
> tools `generate_drill/trap/boombap_pattern` con `seed`/`spice` y contrato `_compose(profile, rng, spice)`
> (gancho forward-compat con el motor de variación de Sprint 2). **Verificado E2E:** drill con la
> firma del género (caja desplazada al tiempo 4). Las firmas salen de la guía §5.

**Síntoma:** El generador solo tiene estilos `basic, house, hiphop, dnb, random`. El patrón de drill (caja desplazada al tiempo 4, tresillos de hats) se programó **a mano** nota por nota.

**Por qué pasa:** La tool es genérica; no codifica las firmas rítmicas de los subgéneros urbanos.

**Workaround actual:** Programación manual de notas con `add_notes_to_clip` (lo hicimos; funciona perfecto y da control total).

**Solución futura (encaja con la visión pedagógica de Cadencia):**
- Tools custom `generate_drill_pattern`, `generate_trap_pattern`, `generate_boombap_pattern` que codifiquen las técnicas de la guía (síncopa, swing MPC, rolls).
- Estas tools propias **son parte de la IP de Cadencia**, no del MCP base.

**Impacto:** Bajo (hay workaround sólido) pero **alto valor de producto**: generar patrones idiomáticos narrando el porqué es exactamente el co-piloto.

---

## L5 — Granularidad del Undo en acciones compuestas (✅ RESUELTA / matizada — Sprint 2, 2026-06-15)

> ✅ **RESUELTA.** Tools `begin_undo_group` / `end_undo_group` (Remote Script: command types
> `begin_undo_step`/`end_undo_step` + métodos que envuelven `Song.begin_undo_step()`/`end_undo_step()`,
> con guarda `hasattr`). **Verificado E2E en Live 12.3:** la API existe (begin NO devuelve `supported:false`)
> y 3 cambios envueltos se revierten con un solo undo.

**Síntoma original (temido):** Una acción del co-piloto = varias sub-acciones MCP; cada una sería su propio paso de Undo, obligando a muchos Ctrl+Z.

**Hallazgo empírico (2026-06-15) — matiz importante:** en una sesión **solo-MCP**, los cambios vía LiveAPI **ya se acumulan en un único paso de undo por defecto** (hasta que hay una interacción de GUI). Verificado: operaciones heterogéneas (cambio de tempo + creación de pista) separadas en el tiempo se revierten **juntas** con un solo undo, sin agrupar explícitamente. Es el comportamiento de Live para cambios de un Control Surface. Por eso el temor original (muchos Ctrl+Z) **no se materializa** en flujo solo-MCP.

**Valor real del agrupado explícito:** en **co-producción** (usuario + AI actuando a la vez). Si el usuario toca la GUI entre sub-acciones del co-piloto, esa interacción **cierra** el paso de undo y las siguientes acciones del AI forman pasos nuevos. `begin/end_undo_group` garantiza que la acción compuesta del AI quede **atómica** (un solo Ctrl+Z) sin importar las interacciones intercaladas. También sirve como contrato explícito y a prueba de futuro.

**Buena práctica:** envolver operaciones compuestas multi-comando (armar un Arrangement con muchos `create_arrangement_clip`, secuencias largas de edición) en `begin_undo_group` … `end_undo_group`.

**Impacto:** Bajo-Medio (el default ya mitiga el caso común; el agrupado cubre el caso de co-edición).

---

## L6 — No se pueden cargar dispositivos en el Master track

> ✅ **RESUELTA (Sprint 1, 2026-06-14).** `_resolve_track(track_index)` con índices especiales
> (`-1`=master, `≤-2`=returns) inyectado en los métodos de device (`_load_browser_item`,
> `_get_device_parameters`, `_set_device_parameter`, `_toggle_device`, `_get_track_info`).
> **Verificado E2E:** Glue Compressor cargado en el Master por MCP + seteados Dry/Wet (0.7) y Attack.
> Nota: el group-bus seguía sin funcionar, pero ya no hace falta — el master es direccionable directo.

**Síntoma:** No se pudo cargar el **Glue Compressor / Saturator en el Master** para la cohesión del máster. `load_instrument_or_effect` con índice del master devuelve "Track index out of range".

**Por qué pasa:** `load_instrument_or_effect` direcciona `song.tracks[index]`, lista que **no incluye** el master (`song.master_track` es un objeto aparte en el LOM). Tampoco los return tracks. `get_master_info` sí lee el master, pero no hay tool para escribirle devices.

**Workaround manual actual:** Arrastrar el Glue Compressor al Master a mano. Receta de máster de la guía: Glue Compressor (ratio ~1.8-2:1, attack 1-3 ms, mix ~70%) + saturación leve; apuntar a -6/-10 LUFS para urbano comercial.

**Solución futura (Sprint 1):**
- Agregar soporte de master/return en las tools de devices: aceptar índices especiales (ej. `track_index = -1` → master) o tools dedicadas `load_on_master` / `get_master_devices` / `set_master_device_parameter`.
- Alternativa sin tocar el Remote Script: crear un **group track "Master Bus"** que agrupe las pistas del beat y procesar ese grupo (sí es indexable). Requiere tools de agrupación robustas.
- Candidato a **PR upstream**.

**Workaround group-bus PROBADO y FALLIDO (2026-06-13):** `create_group_track([...])` devuelve `"property of 'Track' object has no setter"`. La tool intenta setear una propiedad de solo-lectura del LOM — agrupar pistas existentes NO funciona vía este MCP. Confirmado: la masterización es **100% manual** hoy (ni Master directo, ni group bus). Para Sprint 1 hay que arreglar el Remote Script (soporte de master por índice especial) y/o una tool de agrupación que funcione.

**Impacto:** Medio-alto. La masterización es una etapa central; hoy queda 100% manual.

---

## L7 — Edición en la Arrangement View (✅ RESUELTA — Sprint 2, test E2E PASÓ 2026-06-15)

**ESTADO:** Implementada y **validada en vivo** la **creación directa de clips de arrangement**, eliminando la dependencia de la grabación en vivo. En `AbletonMCP_Remote_Script/__init__.py` + `MCP_Server/server.py`:
- `create_arrangement_clip(track_index, clip_index, start_time)` — duplica un clip de Session a la timeline en `start_time` (beats) vía `Track.duplicate_clip_to_arrangement` (trae las notas → arma estructura desde las escenas ya producidas).
- `get_arrangement_clips(track_index)` — **mata el punto ciego**: lee name/start_time/length/is_midi de lo que hay en la timeline.
- `clear_arrangement(track_index=-1)` — borra los clips del arrangement (todas las pistas o una).

**Test E2E (proyecto reggaetón):** la lectura reveló 80 clips de tomas viejas en posiciones basura → `clear_arrangement(-1)` los borró → se armó Intro→Verso→Coro→Drop con 22 `create_arrangement_clip` en posiciones exactas → `get_arrangement_clips` lo confirmó sin decimales basura. Armar la estructura es ahora 100% determinístico. Lo de abajo queda como registro histórico del workaround inestable que esto reemplaza.

**Síntoma:** El MCP construye todo en **Session View**. No hay tools para **crear / mover / cortar / pegar clips en la línea de tiempo del Arrangement**. La estructura final de la canción (intro→verso→coro, fills, fades) hoy se arma a mano.

**Workaround que SÍ funciona:** grabación **Session→Arrangement** vía `toggle_arrangement_record` + `fire_scene` (probado 2026-06-14: arma el record en vivo durante playback y vuelca los clips a la timeline). Pero después, editar/esculpir esa grabación es 100% manual.

**Por qué pasa:** no existen tools tipo `create_arrangement_clip(track, start, length)`, `move_arrangement_clip`, `split_clip`, `set_clip_fade`. El LOM sí lo permite (`Track.create_midi_clip` en arrangement, `Clip.start_marker/end_marker`, loop markers) — falta exponerlo.

**Solución futura (Sprint 2):**
- Tools de arrangement: `create_arrangement_clip`, `duplicate/move/split_arrangement_clip`, `set_clip_fades`, `consolidate`.
- Permitiría armar la estructura completa por código (no solo loops en Session).

**Impacto:** **Alto.** La Arrangement View es donde el loop se vuelve canción; es el flujo de trabajo principal de los productores.

**Hallazgos en uso real (2026-06-15) — la grabación Session→Arrangement vía MCP es MUY inestable:**
- `toggle_arrangement_record` es un *toggle* sin lectura de estado fiable: estando detenido siempre reporta "off" (no arma); solo arma "on" con el transporte ya reproduciendo. Hay que dispararlo y verificar el string de respuesta, a veces 2 veces.
- `jump_to_time(0)` devuelve valores de posición basura (ej. 646, 70, 1.7) aunque a veces sí salta; **hay que verificar con `get_playback_position`** (ese sí es fiable) que `current_song_time == 0` antes de grabar, o la toma arranca en un compás aleatorio.
- **Punto ciego total:** no hay forma de leer los clips del Arrangement por MCP, así que no se puede validar si la toma quedó bien — depende de que el usuario mire la pantalla. Esto causó múltiples tomas fallidas/apiladas en esta sesión.
- No hay tool para **borrar/limpiar el Arrangement** ni para resetear el marcador de fin (quedó pegado en ~2924 beats); limpiar es manual (`Ctrl+A`+`Supr`).

**Recomendación fuerte Sprint 2:** en vez de depender de la grabación en tiempo real, exponer **creación directa de clips de arrangement** (`create_arrangement_clip(track, start, length, source_clip)`) + `clear_arrangement` + lectura de clips de arrangement. Eso elimina todo el forcejeo (timing, toggles, posición) y hace el armado de la estructura 100% determinístico.

---

## L8 — Follow Actions (🚫 LÍMITE DURO — no expuesto en el LOM de Live 12; verificado 2026-06-15)

**Síntoma:** No se puede **automatizar el avance de escenas** (reproducción continua INTRO→VERSO→CORO sin clickear) por código.

**VEREDICTO (2026-06-15):** Las Follow Actions **NO están expuestas en el Live Object Model de Live 12.3**. Era una suposición errónea que "el LOM 11+ las expone": en Live 12 los atributos `follow_action_a/b/chance/time` **no existen** en el objeto `Clip`.
- Test empírico: `get_clip_follow_action` → `{}` (`hasattr(clip, 'follow_action_a')` = False); `set_clip_follow_action` no cambia nada real (reportaba un falso "success").
- Confirmado con context7 (`/websites/cycling74_apiref_lom`): la lista completa de propiedades del `Clip` incluye `launch_mode`, `launch_quantization`, `legato`… pero **ningún `follow_action`**.
- Causa: Ableton rediseñó las Follow Actions (Live 11) y las dejó como función **solo-UI**, sin acceso programático. Es un límite de la plataforma, no de nuestro código.

**Estado del código:** los métodos `get/set_clip_follow_action` (Remote Script) + tools en `server.py` se dejaron **honestos** — detectan la ausencia de atributos y devuelven `{"supported": false, "reason": ...}` en vez de `{}`/falso-éxito. Se conservan por si una futura versión de Live (o versiones anteriores) sí lo exponen.

**Resolución / workaround:** **L7 cubre la necesidad real** — armar la canción en el Arrangement por código y darle play da reproducción continua sin clickear. Para Follow Actions en Session, setearlas a mano en el panel Launch.

**Impacto:** Bajo (mitigado por L7). Reabrir solo si Live expone Follow Actions en el LOM en el futuro.

---

## Resumen de prioridades para Sprint 1

| # | Limitación | Impacto | Estado |
|---|-----------|---------|--------|
| L1 | Params en racks anidados | Alto | ✅ **RESUELTA (Sprint 1)** |
| L6 | Devices en master/returns | Medio-alto | ✅ **RESUELTA (Sprint 1)** |
| L4 | Patrones por género | Alto valor producto | ✅ **RESUELTA (Sprint 1)** |
| L5 | Undo agrupado | Medio | 🟡 Sprint 2 (probable, LOM) |
| L2 | Routing sidechain | Medio | 🟡 Sprint 2 (tal vez, LOM) |
| L3 | Audio/Preferencias | Bajo | ⚪ Límite duro (documentado) |
| L7 | Edición en Arrangement View | **Alto** | 🔴 Sprint 2 (LOM lo permite) |
| L8 | Follow Actions (avance de escenas) | Medio | 🟡 Sprint 2 (LOM lo permite) |

**Nota:** decisión del usuario = parche local, SIN PR upstream. L4 son tools propias de Cadencia (IP pedagógica).
