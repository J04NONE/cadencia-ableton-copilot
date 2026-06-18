"""Cliente MCP stdio para ejecutar los tests del spike de Cadencia Sprint 0.

Habla el mismo protocolo MCP que Claude Desktop usaría, contra el server
local (.venv) que a su vez se conecta al Remote Script de Ableton (TCP 9877).

Uso:
    python spike_client.py t1          # lectura de estado
    python spike_client.py t2          # crear pista MIDI "Bajo"
    python spike_client.py t3          # beat 90bpm + kick (accion compuesta)
    python spike_client.py t4-read     # leer notas del clip de Drums
    python spike_client.py tools       # listar tools disponibles
"""

import asyncio
import json
import sys
import time

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER_EXE = r"C:\Users\muril\Desktop\Proyecto ableton\ableton-mcp\.venv\Scripts\ableton-mcp.exe"

# Indices fijados durante el spike (set por defecto: 4 pistas 0-3)
BAJO_TRACK_INDEX = 4    # creada en T2
DRUMS_TRACK_INDEX = 5   # creada en T3


async def call(session: ClientSession, tool: str, args: dict) -> tuple[str, float]:
    """Llama una tool y devuelve (texto, latencia_segundos)."""
    t0 = time.perf_counter()
    result = await session.call_tool(tool, args)
    dt = time.perf_counter() - t0
    text = result.content[0].text if result.content else ""
    return text, dt


def t_creative() -> None:
    """Prueba el pipeline de Dirección Creativa (Épica A) SIN Ableton: genera una sección."""
    import os
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
    from cadencia.creative import section as _section
    res = _section.generate_section("reggaeton_feid", "verso", key="D#m", seed=1, spice=0)
    print("Estilo:", res["style_id"], "| sección:", res["section"], "| key:", res["key"],
          "| bpm:", res["bpm"])
    for layer, notes in res["layers"].items():
        print("  %-7s %3d notas" % (layer, len(notes)))
    assert res["layers"]["drums"], "drums vacío"
    assert res["layers"]["melody"], "melody vacío"
    print("t-creative OK")


async def main() -> None:
    test = sys.argv[1] if len(sys.argv) > 1 else "t1"

    # t-creative no necesita Ableton ni el servidor MCP: corre el pipeline puro y termina.
    if test == "t-creative":
        t_creative()
        return

    params = StdioServerParameters(command=SERVER_EXE, args=[])

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            timings: dict[str, float] = {}

            if test == "tools":
                tools = await session.list_tools()
                print(f"{len(tools.tools)} tools")
                for t in tools.tools:
                    print("-", t.name)
                return

            if test == "t1":
                text, dt = await call(session, "get_session_info", {})
                timings["get_session_info"] = dt
                print(text)

            elif test == "t2":
                text, dt = await call(session, "create_midi_track", {"index": -1})
                timings["create_midi_track"] = dt
                print(text)
                text, dt = await call(
                    session, "set_track_name",
                    {"track_index": BAJO_TRACK_INDEX, "name": "Bajo"},
                )
                timings["set_track_name"] = dt
                print(text)

            elif test == "t3":
                text, dt = await call(session, "set_tempo", {"tempo": 90.0})
                timings["set_tempo"] = dt
                print(text)
                text, dt = await call(session, "create_midi_track", {"index": -1})
                timings["create_midi_track"] = dt
                print(text)
                text, dt = await call(
                    session, "set_track_name",
                    {"track_index": DRUMS_TRACK_INDEX, "name": "Drums"},
                )
                timings["set_track_name"] = dt
                print(text)
                text, dt = await call(
                    session, "create_clip",
                    {"track_index": DRUMS_TRACK_INDEX, "clip_index": 0, "length": 4.0},
                )
                timings["create_clip"] = dt
                print(text)
                text, dt = await call(
                    session, "generate_drum_pattern",
                    {"track_index": DRUMS_TRACK_INDEX, "clip_index": 0,
                     "style": "hip_hop", "length": 4.0},
                )
                timings["generate_drum_pattern"] = dt
                print(text)

            elif test == "t3b":
                # Dibuja el patron de kick directamente (HU-B2: "dibuja el patron")
                kick_notes = [
                    {"pitch": 36, "start_time": 0.0, "duration": 0.25, "velocity": 110},
                    {"pitch": 36, "start_time": 1.0, "duration": 0.25, "velocity": 90},
                    {"pitch": 36, "start_time": 2.0, "duration": 0.25, "velocity": 110},
                    {"pitch": 36, "start_time": 2.75, "duration": 0.25, "velocity": 90},
                ]
                text, dt = await call(
                    session, "add_notes_to_clip",
                    {"track_index": DRUMS_TRACK_INDEX, "clip_index": 0,
                     "notes": kick_notes},
                )
                timings["add_notes_to_clip"] = dt
                print(text)

            elif test == "t4-read":
                text, dt = await call(
                    session, "get_clip_notes",
                    {"track_index": DRUMS_TRACK_INDEX, "clip_index": 0},
                )
                timings["get_clip_notes"] = dt
                print(text)

            # ---------- Sprint 1: L4 (generadores de género) ----------
            elif test == "t-l4":
                # Crea una pista dedicada para no pisar la sesión y genera drill.
                info_text, _ = await call(session, "get_session_info", {})
                track_count = json.loads(info_text).get("track_count", 0)
                new_index = track_count  # append al final
                text, dt = await call(session, "create_midi_track", {"index": -1})
                timings["create_midi_track"] = dt
                print(text)
                await call(session, "set_track_name",
                           {"track_index": new_index, "name": "L4-test"})
                text, dt = await call(
                    session, "generate_drill_pattern",
                    {"track_index": new_index, "clip_index": 0,
                     "length": 8.0, "seed": 42, "spice": 1},
                )
                timings["generate_drill_pattern"] = dt
                print(text)
                notes_text, dt = await call(
                    session, "get_clip_notes",
                    {"track_index": new_index, "clip_index": 0},
                )
                timings["get_clip_notes"] = dt
                # Verificación de la firma: caja (38) desplazada al tiempo 4 del compás 1 (start 7.0)
                snares = sorted(n["start_time"] for n in json.loads(notes_text).get("notes", [])
                                if n["pitch"] == 38)
                print("snares (start_time):", snares)
                ok = any(abs(s - 7.0) < 0.01 for s in snares)
                print("PASS firma drill (caja en 7.0):", ok)

            # ---------- Sprint 1: L6 (master/returns por índice especial) ----------
            elif test == "t-l6":
                # Lectura del master (índice -1). Si se pasa un URI como argv[2], lo carga.
                text, dt = await call(session, "get_track_info", {"track_index": -1})
                timings["get_track_info(master)"] = dt
                print("MASTER:", text)
                if len(sys.argv) > 2:
                    uri = sys.argv[2]
                    text, dt = await call(
                        session, "load_instrument_or_effect",
                        {"track_index": -1, "uri": uri},
                    )
                    timings["load_on_master"] = dt
                    print("LOAD:", text)
                    text, dt = await call(session, "get_device_parameters",
                                          {"track_index": -1, "device_index": 0})
                    timings["get_device_parameters(master)"] = dt
                    print("MASTER DEV0 PARAMS:", text)

            # ---------- Sprint 1: L1 (racks anidados por ruta) ----------
            elif test == "t-l1":
                # Árbol de dispositivos de la pista dada (argv[2], default 0).
                track_index = int(sys.argv[2]) if len(sys.argv) > 2 else 0
                text, dt = await call(session, "get_device_tree",
                                      {"track_index": track_index})
                timings["get_device_tree"] = dt
                print(text)
                # Si se pasa una ruta (argv[3]), lee sus parámetros anidados.
                if len(sys.argv) > 3:
                    path = sys.argv[3]
                    text, dt = await call(session, "get_nested_device_parameters",
                                          {"track_index": track_index, "path": path})
                    timings["get_nested_device_parameters"] = dt
                    print("NESTED PARAMS:", text)
                # Si se pasan param_index (argv[4]) y value (argv[5]), setea y re-lee.
                if len(sys.argv) > 5:
                    pidx = int(sys.argv[4])
                    val = float(sys.argv[5])
                    text, dt = await call(session, "set_nested_device_parameter",
                                          {"track_index": track_index, "path": path,
                                           "parameter_index": pidx, "value": val})
                    timings["set_nested_device_parameter"] = dt
                    print("SET:", text)
                    text, _ = await call(session, "get_nested_device_parameters",
                                         {"track_index": track_index, "path": path})
                    val_now = json.loads(text)["parameters"][pidx]["value"]
                    print(f"RE-READ param[{pidx}] =", val_now)

            else:
                print(f"test desconocido: {test}")
                return

            total = sum(timings.values())
            print("\n--- LATENCIAS ---")
            for name, dt in timings.items():
                print(f"{name}: {dt:.2f}s")
            print(f"TOTAL: {total:.2f}s")


if __name__ == "__main__":
    asyncio.run(main())
