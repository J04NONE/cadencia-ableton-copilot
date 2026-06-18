# Cadencia — Épica A: Dirección Creativa (rebanada 1) — Diseño

**Fecha:** 2026-06-15
**Estado:** Diseño aprobado (brainstorming)
**Supersede/actualiza:** `docs/superpowers/specs/2026-06-13-cadencia-direccion-creativa-design.md`
**Depende de:** Épica B cerrada (L7 Arrangement ✅, L5 undo ✅, L2 sidechain ✅, L1 racks ✅) — ver `docs/mcp-limitations.md`
**Referencias:** `docs/research/guia_basica_de_producccion.md` (§4 armonía, §5 ritmo, §6–7 mezcla), `findings.md` (decisiones + faro "Nieve")

---

## 1. Problema y hallazgo que reorienta el spec

Los beats del co-piloto salen **genéricos y con el mismo sonido**. El spec original (2026-06-13)
asumía que la producción pasa por los 3 generadores L4 (drill/trap/boombap). **Hallazgo de la
producción real del 2026-06-15:** todos los beats (reggaetón, g-funk, Isaiah Rashad, drill UK) se
compusieron **ad-hoc** por el co-piloto (notas a mano + browser), NO por los generadores — que
además solo hacían **batería**. La genericidad nace de que el co-piloto improvisa nota a nota sin
una dirección estructurada.

## 2. Objetivo

Mover la composición **fuera del ad-hoc**: generadores que produzcan un **beat completo**
(batería + bajo + acordes + melodía) y lo armen en **estructura** (intro/verso/coro/drop) con L7,
**dirigidos por una Style Card** y con identidad melódica real (no relleno). Reproducible (seed) y
con un dial de chispa forward-compat (spice; valor fijo 0 en esta rebanada).

**Éxito cualitativo:** cargar una Style Card y producir un beat idiomático sin componer notas
ad-hoc; misma seed → mismo resultado; el timbre sale de búsquedas de paleta (no presets fijos).

## 3. Decisiones del brainstorming (2026-06-15)

- **Foco:** EXPANDIR los generadores (no solo guiar al co-piloto) → composición determinística rica.
- **Capas v1:** las 4 (batería + bajo/808 + acordes + melodía) **+ estructura** (L7).
- **Motor armónico/melódico = Enfoque C (híbrido):** motor teórico determinista + **fragmentos
  melódicos firma** curados por género en la card (`movimientos_firma`) + MIDI de referencia
  **opcional** (diferido). Es el único enfoque que ataca de frente la melodía genérica sin perder
  reproducibilidad.
- **Estrategia = rebanadas verticales.** Rebanada 1 = **un género end-to-end a chispa 0**.
- **Primer género:** reggaetón/perreo estilo **Feid**, faro = **"Nieve"** (120 BPM, F# maj / D#m,
  perreo electrónico con tinte tech-house, sub profundo, plucks/campanas con reverb, melancólico).

## 4. Arquitectura

```
Style Card (reggaeton_feid.md)   ← datos: tono, modo, progresiones, firmas, paleta, licks, mezcla, estructura
        │  style_loader.py → perfil (dict, validado)
        ▼
 harmony.py  → progresión en el tono → acordes (root + chord_tones)        [motor armónico, NUEVO]
        │
        ├─ compose_drums   (dembow/perreo)            ─┐
        ├─ compose_bass    (sub sigue roots + síncopa) │  cada uno _compose(profile, harmony, rng, spice)
        ├─ compose_chords  (voicings de la progresión) │  → notas {pitch,start,duration,velocity,mute} en beats
        └─ compose_melody  (lick-firma anclado al tono)─┘
        │  server.py: tools que devuelven notas + paleta + mezcla
        ▼
 co-piloto orquesta en Ableton (add_notes_to_clip, browser, L1/L2/L7)
```

**Principio:** la *inteligencia* (composición) es Python puro y testeable en el `.venv`; la
*orquestación* (llamadas a Ableton) la hace el co-piloto, reusando la Épica B. Flujo narratable y
debuggeable, no caja negra.

**Comportamiento por género = DATOS (la Style Card), no ramas `if genre==`.** Los composers son
genéricos parametrizados por el perfil. Agregar un género futuro = agregar una card. Para la
rebanada 1 el esqueleto rítmico es código que *lee* densidades/probabilidades de la card; la
generalización total llega bajo presión de más géneros.

### 4.1 Organización de archivos

| Archivo | Rol | Estado |
|---|---|---|
| `cadencia/styles/reggaeton_feid.md` | Style Card del primer género (faro "Nieve") | nuevo |
| `cadencia/styles/schema.md` | Documentación del esquema de Style Card | nuevo |
| `cadencia/creative/style_loader.py` | Parser MD+YAML → perfil + validación + fallback | nuevo |
| `cadencia/creative/harmony.py` | Motor armónico (escalas/modos/progresiones→acordes/voicings) | nuevo |
| `cadencia/creative/composers.py` | `compose_drums/bass/chords/melody(profile, harmony, rng, spice)` | nuevo |
| `MCP_Server/genre_patterns.py` | Generadores drill/trap/boombap (batería) | se mantiene; helpers reusables |
| `MCP_Server/server.py` | Tools nuevas (`list_style_cards`, `get_style_card`, `generate_section`) | extender |

## 5. Esquema de la Style Card (contrato de datos)

YAML front-matter (parseable) + markdown (legible). Ejemplo `reggaeton_feid.md`:

```yaml
---
id: reggaeton_feid
nombre: "Reggaetón / Perreo melódico (estilo Feid)"
faro: ["Feid — Nieve", "Feid — Ferxxo 100"]

bpm: { min: 118, max: 124, default: 120 }
tono: { default: "D#m", relativos: ["F# maj"] }     # el motor armónico trabaja en cualquiera
modos: ["eolico", "menor_armonica"]

progresiones:                                        # por grados (guía §4); el motor las realiza
  - { nombre: "perreo_oscuro", grados: ["i", "VI", "III", "VII"], compases: 4 }
  - { nombre: "tension",       grados: ["i", "iv", "VI", "V"],     compases: 4 }

firmas_ritmicas:                                     # densidades/acentos que los composers leen
  drums:  { patron: "dembow", kick: "4-on-floor-tinte-techhouse", clap: "tresillo_dembow" }
  bass:   { patron: "sub_sigue_root", sincopa: 0.5, slides: true }
  chords: { ritmo: "plucks_offbeat", densidad: 0.5 }
  melody: { registro: "agudo_campana", densidad: 0.4 }

paleta_sonido:                                       # términos de búsqueda del browser (NO presets fijos)
  bass:   ["sub", "808", "deep bass"]
  chords: ["pluck", "reverb keys", "bell"]
  melody: ["bell", "music box", "airy lead", "pluck"]
  drums:  ["dembow kit", "reggaeton perc", "clap"]

mezcla:
  sidechain: { device: "Compressor", source: "kick", target: "bass" }  # SOLO Compressor NATIVO (L2)
  sub_mono:  { device: "Utility", bass_mono: true, freq_hz: 120 }       # Utility NATIVO al final del bajo (L1)
  reverb_melodia: "alto"

humanizacion: { swing: 0.15, jitter: 0.05, velocity_random: 0.30 }      # composers lo emulan (micro-offsets)

movimientos_firma:                                   # licks/gestos curados → anti-genérico (enfoque C)
  - { capa: "melody", nombre: "campana_descendente", contorno: [0, -2, -3, -5], ritmo: [0.5,0.5,0.5,1.5] }
  - { capa: "bass",   nombre: "octava_previa_al_1",  gesto: "salto_de_octava_antes_del_downbeat" }

rangos_variacion:                                    # insumo del Motor de Variación (rebanada 2)
  melody: { transposicion_motivo: [-2, 2], densidad: [0.3, 0.6] }
  chords: { inversion: [0, 2], densidad: [0.4, 0.7] }
  drums:  { ghost_notes: [0.0, 0.4], rolls: [0.0, 0.3] }

estructura:                                          # macro-dirección para el ensamblado con L7
  intro: { compases: 8,  energia: "baja",  drums: false, bass: false,    chords: true,  melody: false }
  verso: { compases: 16, energia: "media", drums: true,  bass: "plano",  chords: true,  melody: true }
  coro:  { compases: 8,  energia: "alta",  drums: true,  bass: "slides",  chords: true,  melody: true }
  drop:  { compases: 8,  energia: "alta",  drums: true,  bass: "slides",  chords: false, melody: true }
---

# Reggaetón / Perreo melódico (estilo Feid)
Perreo electrónico/club (no dembow clásico de ~92): 120 BPM con tinte tech-house, sub profundo,
plucks/campanas con reverb, tono menor, romántico-melancólico ("Ferxxo sound").
## Identidad
... texto libre (también lo lee el co-piloto como contexto) ...
```

**Notas del esquema:**
- `progresiones` + `modos` → alimentan el motor armónico (acordes reales en el tono).
- `firmas_ritmicas` + `humanizacion` + `rangos_variacion` → composers y Motor de Variación.
- `paleta_sonido` = términos de **búsqueda del browser** (no presets fijos) → variedad de timbre.
- `movimientos_firma` = licks curados (enfoque C) → melodía con identidad.
- `mezcla`: **solo dispositivos nativos** (Compressor para sidechain L2, Utility para Bass Mono).
  Evita VSTs de terceros (riesgo de routing read-only en el LOM).
- `estructura`: el ensamblador L7 la usa para construir la canción modulando capas/energía.
- `schema.md` documenta cada campo; el loader valida y, si falta algo, usa defaults con aviso claro.

## 6. Motor armónico + composers

**`harmony.py` (puro, sin estado):**
- `escala(tonica, modo)` → pitches permitidos (eólico, menor armónica, frigio…).
- `progresion_a_acordes(grados, tonica, modo)` → `[{root, chord_tones[], grado}]`.
  Ej.: D#m eólico + `["i","VI","III","VII"]` → D#m, B, F#, C#.
- `voicing(acorde, registro, inversion)` → pitches concretos (cierre/apertura).

**`composers.py` — cada capa `(profile, harmony, rng, spice)` → notas en beats:**
- `compose_drums` → dembow/perreo desde `firmas_ritmicas.drums`; reusa helpers de `genre_patterns.py`.
- `compose_bass` → roots de la progresión + síncopa del género; slides (gesto `octava_previa_al_1`).
- `compose_chords` → voicings de la progresión como plucks offbeat (densidad de la card).
- `compose_melody` → **enfoque C**: toma un `movimientos_firma` (contorno + ritmo), lo **ancla a
  notas del acorde/escala** en el tono real, y varía dentro de `rangos_variacion`. Identidad, no relleno.
- **Humanización:** swing/jitter/velocity_random aplicados como micro-offsets deterministas al final
  de cada composer (emulación; groove nativo del Groove Pool = enhancement futuro).

## 7. Tools MCP, ensamblador de estructura y flujo

**Tools nuevas en `server.py`:**
- `list_style_cards()` / `get_style_card(id)` → descubrir/inspeccionar.
- `generate_section(style_id, section, key=None, seed=None, spice=0)` → caballo de batalla.
  Devuelve, respetando `estructura[section]` (capas activas + energía):
  - notas por capa activa,
  - términos de `paleta_sonido` (para que el co-piloto busque instrumentos),
  - directivas de `mezcla` (sidechain L2, Bass Mono L1).

**Flujo de producción (el co-piloto orquesta):**
1. Lee la card; elige tono (default D#m) y seed.
2. Por sección/escena: `generate_section` → notas + paleta + mezcla.
3. Crea pistas, busca instrumentos con la paleta (browser), carga, crea clips, `add_notes_to_clip`.
4. Aplica mezcla: L2 (Compressor nativo, sidechain bass←kick) + L1 (Utility Bass Mono).
5. Con L7 coloca los clips por sección en el arrangement según `estructura` → beat completo.

**Ensamblador de estructura:** orquestado con las tools L7 existentes leyendo `estructura`. Sin tool
nueva pesada.

## 8. Manejo de errores

- Style Card mal formada → error de validación claro + defaults del género (no rompe).
- Género sin card → el co-piloto lo dice y ofrece crear una card mínima.
- Sin tono → default de la card.
- (Rebanadas futuras) MIDI ilegible/vacío → seguir solo con la card.

## 9. Testing / validación

- **Unit (puro, sin Ableton):**
  - `harmony`: progresión→acordes correctos en el tono (asserts sobre chord_tones).
  - `composers`: misma seed → mismas notas; estructura de nota válida; capas respetan la sección.
  - `style_loader`: parseo + validación de esquema + fallback a defaults.
- **Integración:** subcomando `t-creative` en `cadencia/spike/spike_client.py` — carga
  `reggaeton_feid`, llama `generate_section`, asegura el contrato (capas, paleta, mezcla).
- **E2E vivo:** producir un beat completo estilo Feid y escucharlo (criterio cualitativo).

## 10. Dependencias

- Ninguna nueva en la rebanada 1 (YAML ya disponible; el motor armónico es Python puro).
- `mido` (MIDI de referencia) entra en la rebanada 3. `librosa` (audio) sigue diferido.

## 11. Alcance y secuencia (rebanadas)

**Rebanada 1 (este spec) — EN ALCANCE, chispa fija 0:**
schema + `reggaeton_feid.md` + `style_loader.py` + `harmony.py` + `composers.py` (4 capas) +
tools (`list_style_cards`/`get_style_card`/`generate_section`) + orquestación a beat completo con
L1/L2/L7 + tests (unit + `t-creative` + E2E).

**DIFERIDO:**
- **Rebanada 2:** Motor de Variación completo (seed + spice 0–3 modulando todas las capas vía
  `rangos_variacion`) + `cadencia/prompts/system_prompt.md` (proceso creativo: comprometerse con una
  dirección, narrarla, proponer variantes, mover el dial de chispa).
- **Rebanada 3:** Más Style Cards (drill, trap, g-funk…) + MIDI de referencia (`mido` + repo
  free-midi-chords) + Ensamblador del Brief completo (card + MIDI + brief conversacional + chispa).
- **Más adelante:** groove nativo del Groove Pool; referencia por audio (`librosa`).

## 12. Criterios de éxito (rebanada 1)

1. Cargar `reggaeton_feid` y producir un beat completo (4 capas + estructura) **100% por el
   pipeline**, sin componer notas ad-hoc.
2. Armonía coherente (acordes reales en D#m siguiendo la progresión de la card).
3. La melodía usa un `movimientos_firma` anclado al tono → identidad, no relleno.
4. Misma seed + misma card → mismo resultado (reproducible; test de igualdad).
5. El timbre sale de búsquedas de `paleta_sonido` (no presets fijos).
6. Suena reconociblemente "perreo Feid" al escucharlo (juicio del usuario).
