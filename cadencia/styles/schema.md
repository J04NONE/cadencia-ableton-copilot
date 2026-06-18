# Esquema de Style Card (Cadencia — Dirección Creativa)

Una Style Card es un archivo Markdown en `cadencia/styles/<id>.md` con **front-matter YAML**
(entre dos `---`) parseable + cuerpo Markdown legible. El front-matter es el contrato que consume
el pipeline de generación (`style_loader` → `harmony` + `composers` → `section`).

Convenciones:
- **Grados romanos:** MAYÚSCULA = tríada mayor (`VI`, `III`), minúscula = tríada menor (`i`, `iv`).
- **Modos válidos:** `eolico`, `menor_armonica`, `frigio`, `dorico`, `jonico`.
- **Tono:** texto tipo `"D#m"` (sufijo `m` = menor → modo `eolico` por defecto).
- **Tiempos/posiciones:** en beats (4 = 1 compás 4/4).

## Campos del front-matter

| Campo | Tipo | Obligatorio | Descripción / ejemplo |
|---|---|---|---|
| `id` | str | sí | Identificador único = nombre de archivo sin `.md`. Ej. `reggaeton_feid`. |
| `nombre` | str | sí | Nombre legible del estilo. |
| `faro` | lista[str] | no | Tracks de referencia (faros estéticos). Ej. `["Feid — Nieve"]`. |
| `bpm` | dict | no | `{ min, max, default }` en BPM. |
| `tono` | dict | sí | `{ default: "D#m", relativos: [...] }`. El motor armónico trabaja en `default`. |
| `modos` | lista[str] | sí | Modos sugeridos (de la lista válida). El primero es el principal. |
| `progresiones` | lista[dict] | sí | Cada una `{ nombre, grados: [...], compases }`. `grados` = romanos. |
| `firmas_ritmicas` | dict | sí | Por capa (`drums/bass/chords/melody`): densidades/acentos que leen los composers. |
| `paleta_sonido` | dict | sí | Por capa: **términos de búsqueda del browser** (NO presets fijos). Fuerza variedad de timbre. |
| `mezcla` | dict | no | `sidechain` (solo Compressor NATIVO, L2), `sub_mono` (Utility NATIVO, L1), `reverb_melodia`. |
| `humanizacion` | dict | no | `{ swing, jitter, velocity_random }`. Los composers lo emulan con micro-offsets. |
| `movimientos_firma` | lista[dict] | no | Licks/gestos curados (Enfoque C). Melodía: `{ capa, nombre, contorno[], ritmo[] }`. Anti-genérico. |
| `rangos_variacion` | dict | no | Límites por capa para el Motor de Variación (rebanada 2). Ej. `inversion: [0,2]`. |
| `estructura` | dict | sí | Por sección (`intro/verso/coro/drop`): `{ compases, energia, drums, bass, chords, melody }`. Macro-dirección para armar con L7. |

## Detalle de subcampos clave

- **`firmas_ritmicas.bass.sincopa`** (float): desplazamiento en beats del 2º golpe del bajo.
- **`firmas_ritmicas.<capa>.densidad`** (float 0–1): cuántos eventos por compás (umbral en los composers).
- **`mezcla.sidechain`**: `{ device: "Compressor", source: <pista>, target: <pista> }`. Solo el
  Compressor nativo expone el routing de sidechain en el LOM (L2); VSTs de terceros = riesgo read-only.
- **`mezcla.sub_mono`**: `{ device: "Utility", bass_mono: true, freq_hz: <Hz> }`. Utility nativo al
  final de la cadena del bajo; activar Bass Mono con corte en `freq_hz`.
- **`movimientos_firma[].contorno`** (lista[int]): grados relativos en semitonos respecto a un ancla;
  el composer los **ancla a la escala/tono real** (Enfoque C).
- **`movimientos_firma[].ritmo`** (lista[float]): duración en beats de cada nota del contorno.
- **`estructura.<seccion>.{drums,bass,chords,melody}`**: `true`/`false` (capa activa) o un string-directiva
  (ej. bass `"plano"` / `"slides"`) que el composer interpreta.

## Validación y fallback

`style_loader.validate()` exige los campos obligatorios (`id`, `nombre`, `tono`, `modos`,
`progresiones`, `firmas_ritmicas`, `paleta_sonido`, `estructura`). Si falta uno, `load()` lanza un
error claro. Campos opcionales ausentes → los composers usan defaults internos.
