# Cadencia — Backlog de Historias de Usuario (HU) unificado

**Última actualización:** 2026-06-15
**Rol "productor/usuario":** ingeniero de software sin experiencia musical previa que co-produce dirigiendo al co-piloto en lenguaje natural.
**Fuentes:** `Cadencia_Charter.md`, `docs/mcp-limitations.md`, los specs en `docs/superpowers/specs/`.

> Este documento es el **backlog único** de HU del proyecto. Cada HU referencia su spec/limitación.
> Estado: ✅ hecho · 🟡 en curso · ⬜ pendiente.

---

## Épica 0 — Spike & fundaciones (Sprint 0) ✅

- **HU-0.1** ✅ Conectar Claude ↔ Ableton por MCP y validar el loop lenguaje natural → acción → relectura. *(spike GO, `docs/spike-results.md`)*
- **HU-0.2** ✅ Co-producir un beat real actuando + narrando + co-editando. *(sesión drill 2026-06-12)*

## Épica 1 — Capacidad técnica del co-piloto (Sprint 1) ✅

- **HU-1.1** ✅ **(L1)** Editar parámetros de dispositivos anidados en racks (ej. Glide del 808) → `get_device_tree` + `set_nested_device_parameter`.
- **HU-1.2** ✅ **(L6)** Cargar/parametrizar devices en el Master y returns por índice especial (`-1`=master) → masterización por código.
- **HU-1.3** ✅ **(L4)** Generar patrones idiomáticos por género (`generate_drill/trap/boombap_pattern`) con `seed`/`spice` y contrato `_compose(profile, rng, spice)`.

---

## Épica B — Cerrar limitaciones técnicas restantes (Sprint 2 — PARTE 1, prioridad) 🔴

> Decisión del usuario (2026-06-15): **arrancar Sprint 2 cerrando estas limitaciones** antes del núcleo creativo.

- **HU-B1** ✅ **(L7) Arrangement por código.** Como productor, quiero que el co-piloto **coloque/lea/limpie clips en la línea de tiempo del Arrangement** (`create_arrangement_clip`, `get_arrangement_clips`, `clear_arrangement`) para armar la estructura de la canción de forma **determinística**, sin la grabación en vivo frágil. **CERRADA 2026-06-15** (test E2E PASÓ). `move/split/set_clip_fades` diferidos (no necesarios para armar estructura; abrir si hacen falta).
  - *Dolor real (resuelto):* toda la sesión 2026-06-14/15 se fue en pelear la grabación Session→Arrangement (toggle inestable, `jump_to_time` no fiable, punto ciego). Ver `mcp-limitations.md` L7.
  - *Criterio cumplido:* se armó Intro→Verso→Coro→Drop por código (22 clips en posiciones exactas) y `get_arrangement_clips` lo confirmó, sin tocar el mouse.
- **HU-B2** 🚫 **(L8) Follow Actions — LÍMITE DURO.** Como productor, quería **reproducción continua de escenas** por código. **NO VIABLE:** las Follow Actions no están expuestas en el LOM de Live 12.3 (verificado 2026-06-15; ver `mcp-limitations.md` L8). **Mitigado por HU-B1 (L7):** armar la canción en el Arrangement y dar play da el mismo resultado. Reabrir solo si Live expone la API en el futuro.
- **HU-B3** ✅ **(L2) Fuente de sidechain.** Como productor, quiero que el co-piloto **elija la fuente del sidechain** (Audio From) por código. **CERRADA 2026-06-15:** tools `get_sidechain_routing`/`set_sidechain_source` — el `CompressorDevice` SÍ expone `input_routing_type`/`input_routing_channel` en el LOM de Live 12 (¡viable, no era límite duro!). Test E2E PASÓ. Ver `mcp-limitations.md` L2.
- **HU-B4** ✅ **(L5) Undo agrupado.** Como productor, quiero que una acción compuesta del co-piloto sea **un solo Undo**. **CERRADA 2026-06-15:** tools `begin_undo_group`/`end_undo_group` (`Song.begin/end_undo_step`) funcionan en Live 12.3. Matiz: en sesión solo-MCP los cambios LiveAPI **ya colapsan** en un undo por defecto; el agrupado explícito garantiza atomicidad en **co-producción** (cuando el usuario toca la GUI entre sub-acciones). Ver `mcp-limitations.md` L5.
- **HU-B5** ⬜ *(menor)* Tool de **guardado/export** asistido (hoy `Ctrl+S` y Export son 100% manuales).
- **HU-B-L3** ⚪ **(L3)** Config de audio/Preferencias globales = **límite duro** del LOM (solo documentado, no se implementa).

## Épica A — Dirección Creativa (Sprint 2 — PARTE 2, núcleo) ⬜

> Spec: `docs/superpowers/specs/2026-06-13-cadencia-direccion-creativa-design.md`.

- **HU-A1** ⬜ **Style Cards.** Cargar una ficha de estilo (`cadencia/styles/*.md`) → el co-piloto produce idiomático sin recodificar.
- **HU-A2** ⬜ **Dial de chispa (0–3).** Controlar cuán arriesgada/audaz es la propuesta.
- **HU-A3** ⬜ **Variación por seed.** Dos seeds → dos beats distintos del mismo estilo (mata lo genérico).
- **HU-A4** ⬜ **MIDI de referencia** (`mido`). Fijar progresión/ritmo exactos; pisa los defaults de la card.
- **HU-A5** ⬜ **System prompt creativo.** El co-piloto se compromete con una dirección y narra cada decisión atada al Brief.
- **HU-A6** ⬜ **Brief Creativo** = Style Card + MIDI + brief + chispa, fusionado por el Ensamblador.

## Épica C — Capa pedagógica (futuro, semilla ya plantada) ⬜

- **HU-C1** ⬜ Narrar el porqué de cada decisión en lenguaje llano (semilla = `explanation` de los generadores L4).
- **HU-C2** ⬜ `describe_state_for_beginner`, `explain_last_action`, `suggest_next_step`.
- **HU-C3** ⬜ Lección guiada "Mi primer beat".

## Épica D — Producto / interfaz (diferido) ⬜

- **HU-D1** ⬜ Web app (React) al lado de Ableton vía REST API (validada en el spike, puerto 8000).
- **HU-D2** ⬜ Voz (TTS/STT), export de progreso, multiusuario.

---

## Orden de ataque del Sprint 2 (acordado)

1. **Épica B primero** (limitaciones técnicas) — empezando por **HU-B1 (Arrangement, L7)**, que es el cuello de botella para terminar canciones.
2. Luego **Épica A** (Dirección Creativa) — el núcleo anti-genérico.
3. Épica C (pedagógica) y D (producto) quedan para sprints posteriores.
