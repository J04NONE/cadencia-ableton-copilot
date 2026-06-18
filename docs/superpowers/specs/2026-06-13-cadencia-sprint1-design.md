# Cadencia — Sprint 1: Capacidades del co-piloto (L1 + L6 + L4)

**Fecha:** 2026-06-13
**Estado:** Diseño aprobado (brainstorming)
**Predecesor:** `docs/superpowers/specs/2026-06-11-cadencia-sprint0-design.md` (spike GO)
**Referencias:** `docs/mcp-limitations.md`, `guia_basica_de_producccion.md`, `progress.md`

---

## 1. Objetivo

Que el co-piloto pueda **producir y masterizar un beat completo sin pasos manuales**.
Sprint 1 = veta de **capacidad técnica primero** (la capa pedagógica viene después).

Se atacan tres limitaciones descubiertas en la sesión de drill (2026-06-12):

- **L1** — parámetros de dispositivos anidados dentro de Racks.
- **L6** — cargar/parametrizar dispositivos en el Master y los Return tracks.
- **L4** — generadores de patrones idiomáticos por género (drill / trap / boom-bap).

**Fuera de alcance (explícito):** L2 (routing de sidechain) y L5 (undo agrupado) → Sprint 2.
L3 (audio / preferencias globales) → límite duro del LOM, solo documentado. **Sin PR upstream**: parche local (decisión del usuario).

## 2. Criterio de éxito (prueba de aceptación)

Rehacer **únicamente por MCP** (sin tocar Ableton con el mouse) los 3 pasos que en la sesión
de drill quedaron manuales:

1. **L1:** activar el **Glide/portamento** del sintetizador anidado dentro del rack "808 Pure"
   → al disparar una nota con destino más agudo, se oye el slide.
2. **L6:** cargar un **Glue Compressor en el Master** y setear ratio ≈1.8, attack 1–3 ms, mix ≈70%
   (receta de máster de la guía, §7).
3. **L4:** generar el patrón de **drill** (caja al tiempo 4 + tresillos de hats + open hat en tiempo 1)
   con una sola tool, sin programar nota por nota.

**Regresión:** los 6 tests del spike (T1–T6) siguen pasando.

## 3. Arquitectura (sin cambios estructurales)

```
Claude → tool FastMCP (MCP_Server/server.py) → TCP 9877
       → dispatch por command_type (AbletonMCP_Remote_Script/__init__.py)
       → método _xxx → Live Object Model (LOM)
```

- **L1 y L6** agregan command types nuevos al dispatch y tocan el Remote Script.
- **L4** vive 100% en el server (Python puro): compone notas y las empuja con el
  `add_notes_to_clip` que ya funciona. **No agrega command types ni toca el Remote Script.**

Direccionamiento actual confirmado en el código: por índice
(`song.tracks[i].devices[j].parameters[k]`). Los racks exponen `device.chains[].devices[]`.
El master es `song.master_track` (objeto aparte, **fuera** de `song.tracks`); los returns son
`song.return_tracks[]`.

---

## 4. Componente L6 — Master/returns por índice especial (Remote Script)

### Decisión de diseño
**Índice especial** en lugar de tools dedicadas: reusa toda la superficie de tools de device.

### Helper central
```python
def _resolve_track(self, track_index):
    if track_index == -1:
        return self._song.master_track
    if track_index <= -2:
        ridx = abs(track_index) - 2          # -2 -> return 0, -3 -> return 1, ...
        if ridx >= len(self._song.return_tracks):
            raise IndexError("Return track index out of range")
        return self._song.return_tracks[ridx]
    if track_index < 0 or track_index >= len(self._song.tracks):
        raise IndexError("Track index out of range")
    return self._song.tracks[track_index]
```

### Métodos que adoptan `_resolve_track` (solo los de **device**)
- `_load_instrument_or_effect`
- `_get_device_parameters`
- `_set_device_parameter`
- `_toggle_device`
- `_get_track_info` (lectura; útil para que el AI vea qué hay en el master)

**No** se tocan métodos de clip / arm / notas: el master no tiene `clip_slots` ni `arm`.

### Riesgo a validar en spike
Que `master_track` acepte la **carga** de un device por el mismo camino de browser que usa hoy
`_load_instrument_or_effect`. Si el LOM lo rechaza para el master, fallback acotado: una tool
dedicada `load_on_master(uri)` que use el path de carga que sí funcione, manteniendo `set/get/toggle`
por índice especial.

### Convención
Documentar la convención en el docstring de las tools afectadas en `server.py`:
`track_index = -1` → Master, `-2` → Return 0, `-3` → Return 1, etc.

---

## 5. Componente L1 — Racks anidados por ruta de dispositivo (Remote Script)

### Decisión de diseño
**Ruta de dispositivo** (genérica, soporta cualquier profundidad) + un `get_device_tree` para
que el AI descubra la ruta sin adivinar.

### Formato de ruta
Cadena `"d/c/d/c/d…"` relativa al track:
- 1er segmento = índice de device en `track.devices`
- 2º segmento = índice de chain en `device.chains`
- 3er segmento = índice de device en `chain.devices`
- … alternando device/chain.

Ejemplo: el sinte dentro de la 1ª cadena del 1er rack del track = `"0/0/0"`.

### Resolver
```python
def _resolve_device(self, track, path):
    segments = [int(s) for s in str(path).split("/") if s != ""]
    if not segments:
        raise IndexError("Empty device path")
    if len(segments) % 2 == 0:
        raise IndexError("Invalid device path (debe tener nº impar de segmentos: device[/chain/device]*): " + str(path))
    device = track.devices[segments[0]]
    i = 1
    while i < len(segments):
        if not hasattr(device, "chains"):
            raise IndexError("Device at path is not a rack (no chains): " + str(path))
        chain = device.chains[segments[i]]      # IndexError -> "Chain index out of range en path ..."
        device = chain.devices[segments[i + 1]]
        i += 2
    return device
```

### Tools / command types nuevos
- `get_device_tree(track_index)` → árbol `device → chains → devices → params` (recursivo) para descubrir rutas.
- `get_nested_device_parameters(track_index, path)` → mismos campos que `get_device_parameters` hoy.
- `set_nested_device_parameter(track_index, path, parameter_index, value)` → mismo clamp y validación de `is_enabled` que el método actual.

### Combina con L6
La ruta usa `_resolve_track` para obtener el track de partida, así que `track_index = -1`
permite navegar racks **dentro del master** gratis.

---

## 6. Componente L4 — Generadores de género (MCP server, Python puro)

### Decisión de diseño
**Lado server**: cero ciclo de despliegue (no se toca el Remote Script), fácil de testear,
y es donde vive la IP pedagógica de Cadencia.

### Tools
- `generate_drill_pattern(track_index, clip_index, length=4, seed=None, spice=0, humanize=True)`
- `generate_trap_pattern(track_index, clip_index, length=4, seed=None, spice=0, humanize=True)`
- `generate_boombap_pattern(track_index, clip_index, length=4, seed=None, spice=0, swing=True)`

Cada una: crea el clip si falta, compone la lista de notas en Python, y la empuja con
`add_notes_to_clip`. Mapeo GM: KICK 36, SNARE 38, CLOSED_HH 42, OPEN_HH 46, CLAP 39.

Devuelven, además del resultado, una **`explanation`** (texto) de qué se hizo y por qué
— semilla de la futura capa pedagógica.

### Gancho forward-compat con Dirección Creativa (Sprint 2)
**Decisión:** L4 nace ya preparado para el motor de variación de Sprint 2, para no ser
trabajo descartable. Ver `docs/superpowers/specs/2026-06-13-cadencia-direccion-creativa-design.md`.

- **`seed`** (int|None): RNG reproducible. Misma seed + mismos args → mismo patrón. `None` = aleatorio.
- **`spice`** (int 0–3): "dial de chispa". `0` = patrón canónico del género (determinista si hay seed);
  `1–3` = más variación/movimientos-firma/wildcards dentro de rangos seguros.
- **Contrato interno:** la lógica de cada generador se estructura como
  `_compose(profile, rng, spice) → notes`, donde en Sprint 1 `profile` es un **perfil default
  hardcodeado por género** (las firmas de la guía §5). En Sprint 2, el Ensamblador del Brief
  inyecta el `profile` desde una Style Card / MIDI **sin reescribir el generador**.

En Sprint 1 el alcance real es: `seed` funciona, `spice=0` da el patrón canónico, y `spice>0`
da variación mínima (no hace falta el motor completo todavía). Lo que importa es que la **firma
de la función y el contrato `_compose(profile, rng, spice)` queden fijados ahora.**

### Firmas rítmicas (de `guia_basica_de_producccion.md` §5)

**Drill**
- Hats: patrón sincopado de **tresillos** espaciados a intervalos de 3/4 de compás (sensación de trote elástico), con ligera modulación de velocity/tono.
- Caja: el **segundo golpe se desplaza al tiempo 4** (no al 3) → firma del género.
- Open hat en el **tiempo 1** de cada patrón; 1–2 percusiones cortas en los huecos.
- (El slide del 808 NO lo genera esta tool: se logra con el Glide vía L1 + notas base/destino.)

**Trap**
- Hats rellenos (cada 2 pasos) con **rolls/ráfagas de tresillos** intermitentes y rampa de velocity ascendente (efecto glitch §5).
- Kick sincopado; caja en 2 y 4.

**Boom-bap (estilo J Dilla, §5)**
- Kick con **velocidad variada** nota a nota (emular baterista real).
- Caja **arrastrada unos ms tarde** respecto a la rejilla (balanceo perezoso).
- Hats: semicorcheas lineales regulares; cowbell + open hat en el 2º compás.
- `swing=True` → desplazamiento orgánico tipo "Swing MPC 3000 8ths 57" emulado por offset temporal (no se aplica el groove real de Ableton; se simula el feel desalineando los golpes).

> Nota: el groove real "Swing MPC 3000" vive en el Groove Pool de Ableton. Aquí se **emula** el feel
> con micro-offsets de tiempo. Aplicar el groove nativo queda como mejora futura (tool de groove).

---

## 7. Manejo de errores

- `_resolve_track` / `_resolve_device` lanzan `IndexError` con mensaje claro y accionable
  ("Return track index out of range", "Chain index out of range en path 6/0/2",
  "Device at path is not a rack").
- Master/return sin device en el índice pedido → mensaje explícito, sin crash del bridge.
- L4: validar que el track destino existe; crear el clip si falta (mismo patrón que `_generate_drum_pattern`).
- Mantener el patrón existente: el método del Remote Script hace `log_message` + `raise`; el server
  propaga el error como hoy.

## 8. Testing / validación

Mismo estilo reproducible que el spike (`cadencia/spike/spike_client.py`):

- Nuevos subcomandos del cliente:
  - `t-l6` → carga Glue Compressor en master (`track_index=-1`), setea ratio/attack/mix, relee y verifica.
  - `t-l1` → `get_device_tree` del track del 808, navega al sinte, activa Glide, relee y verifica.
  - `t-l4` → genera drill/trap/boombap, relee notas y verifica firmas (caja en tiempo 4, etc.).
- **Regresión:** re-correr `t1`–`t6`.
- Cada subcomando imprime PASS/FAIL + latencia.

### Ciclo de iteración (importante)
- **L4** itera rápido: solo server → reiniciar el MCP server (o Claude). **Sin reiniciar Ableton.**
- **L1 / L6** arrastran el ciclo doloroso del Remote Script:
  1. Editar en el repo clonado (`ableton-mcp/AbletonMCP_Remote_Script/__init__.py` y `MCP_Server/server.py`).
  2. Copiar el Remote Script a **las dos** carpetas:
     `%APPDATA%\Ableton\Live 12.3\Preferences\User Remote Scripts\AbletonMCP\`
     y `C:\ProgramData\Ableton\Live 12 Suite\Resources\MIDI Remote Scripts\AbletonMCP\`.
  3. **Reiniciar Ableton** (recargar la superficie de control NO re-importa el módulo Python).

## 9. Orden de implementación sugerido

1. **L4** primero (sin riesgo de Remote Script, valida el loop de notas y da victoria rápida).
2. **L6** (un solo helper, alto impacto: desbloquea masterización).
3. **L1** (lo más complejo; se apoya en `_resolve_track` de L6).
4. Subcomandos de test + regresión T1–T6.
5. Actualizar `docs/mcp-limitations.md` (marcar L1/L6/L4 como resueltas) y `progress.md`.

## 10. Archivos afectados

| Archivo | Cambio |
|---|---|
| `ableton-mcp/AbletonMCP_Remote_Script/__init__.py` | `_resolve_track`, `_resolve_device`, command types L1/L6; inyectar resolver en métodos de device |
| `ableton-mcp/MCP_Server/server.py` | tools `get_device_tree`, `get/set_nested_device_parameter`; `generate_drill/trap/boombap_pattern`; docstrings de convención de índice especial |
| `cadencia/spike/spike_client.py` | subcomandos `t-l1`, `t-l6`, `t-l4` |
| `docs/mcp-limitations.md` | marcar L1/L6/L4 resueltas |
| `progress.md` | registrar Sprint 1 |
