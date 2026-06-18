"""Test TCP crudo contra el Remote Script (puerto 9877) con timeout largo.

Permite ver si las respuestas llegan tarde (timeout del MCP server) o nunca.
Uso: python raw_tcp_test.py <comando_json>
"""

import json
import socket
import sys
import time

COMMANDS = {
    "add_notes": {
        "type": "add_notes_to_clip",
        "params": {"track_index": 5, "clip_index": 0, "notes": [
            {"pitch": 36, "start_time": 0.0, "duration": 0.25, "velocity": 110},
            {"pitch": 36, "start_time": 1.0, "duration": 0.25, "velocity": 90},
            {"pitch": 36, "start_time": 2.0, "duration": 0.25, "velocity": 110},
            {"pitch": 36, "start_time": 2.75, "duration": 0.25, "velocity": 90},
        ]},
    },
    "drum_pattern": {
        "type": "generate_drum_pattern",
        "params": {"track_index": 5, "clip_index": 0,
                   "style": "hip_hop", "length": 4.0},
    },
    "get_notes": {
        "type": "get_clip_notes",
        "params": {"track_index": 5, "clip_index": 0},
    },
    "session": {"type": "get_session_info", "params": {}},
}

cmd = COMMANDS[sys.argv[1]] if sys.argv[1] in COMMANDS else json.loads(sys.argv[1])

s = socket.create_connection(("localhost", 9877), timeout=60)
t0 = time.perf_counter()
s.sendall(json.dumps(cmd).encode("utf-8"))

chunks = []
try:
    while True:
        data = s.recv(8192)
        if not data:
            break
        chunks.append(data)
        try:
            json.loads(b"".join(chunks).decode("utf-8"))
            break  # JSON completo
        except json.JSONDecodeError:
            continue
except socket.timeout:
    print(f"TIMEOUT tras {time.perf_counter() - t0:.1f}s sin respuesta completa")

dt = time.perf_counter() - t0
raw = b"".join(chunks).decode("utf-8", errors="replace")
print(f"[{dt:.2f}s] {raw[:2000]}")
s.close()
