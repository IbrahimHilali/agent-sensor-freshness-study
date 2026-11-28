"""Phase 5 fault classes (PROTOCOL.md, Phase 5): which checks reject which faults, and where.

Receivers compared:
  U  - unauthenticated, in memory: SensorStream on frames whose sensor identity is in the payload
       (what every receiver in phases 1-4 was)
  A  - authenticated, in memory: ObservationReceiver over loopback mutual TLS, grant binds
       (certificate principal, stream) -> sensor
  AD - authenticated + durable: as A with ObservationStateStore (synchronous=EXTRA)

Usage: PYTHONPATH=<physical-protocols/src>:<physical-protocols/tests> python3 faults.py OUT.json
"""
import asyncio
import hashlib
import json
import pathlib
import ssl
import sys
import tempfile

from physical_protocols.core import OBSERVATION, Frame, ProtocolError, encode
from physical_protocols.observation_store import ObservationStateStore
from physical_protocols.profiles import Observation
from physical_protocols.secure_observations import ObservationReceiver
from physical_protocols.sensor_stream import SensorStream
from physical_protocols.tls_transport import client_context
from test_mtls_integration import make_ca, make_cert

SENSOR, STREAM = "proximity.person", 7
GENUINE_AFTER = 20   # genuine frames sent after each fault, to see whether the stream recovers


def frame(seq, t, sensor=SENSOR, value=1.0):
    return Frame(OBSERVATION, STREAM, seq, Observation(sensor, value, "m", t).serialize())


# Each scenario: (name, prefix of genuine frames, fault frames from the sender, sender, restart?)
# sender is "sensor" (the genuine publisher's credentials) or "attacker" (no grant / other cert).
def scenarios():
    g = [frame(s, 1000 + 100 * s) for s in range(1, 11)]
    nxt = [frame(s, 1000 + 100 * s) for s in range(11, 11 + GENUINE_AFTER)]
    return [
        ("exact duplicate", g, [g[-1]], "sensor", False, nxt),
        ("adjacent reorder", g[:-1], [g[-1], g[-2]], "sensor", False, nxt),
        ("timestamp regression, sequence increases", g, [frame(11, 500)], "sensor", False,
         [frame(s, 1000 + 100 * s) for s in range(12, 12 + GENUINE_AFTER)]),
        ("wrong sensor name", g, [frame(11, 2100, sensor="proximity.other")], "sensor", False, nxt),
        ("injected frame, forged high sequence", g, [frame(2**40, 1000 + 100 * 11, value=9.9)], "attacker", False, nxt),
        ("replay of old frame after receiver restart", g, [g[2]], "sensor", True, nxt),
    ]


async def run_authenticated(root, peer, durable):
    results = {}
    for name, prefix, faults, sender, restart, after in scenarios():
        tmp = tempfile.mkdtemp()
        store = ObservationStateStore(f"{tmp}/obs.db") if durable else None
        rx = ObservationReceiver({(peer, STREAM): SENSOR}, store=store)
        server = await rx.serve("127.0.0.1", 0, root / "server.pem", root / "server.key", root / "ca.pem")
        port = server.sockets[0].getsockname()[1]

        async def send(f, who):
            ctx = client_context(root / f"{who}.pem", root / f"{who}.key", root / "ca.pem")
            try:
                r, w = await asyncio.open_connection("127.0.0.1", port, ssl=ctx, server_hostname="localhost")
                w.write(encode(f))
                await w.drain()
                await asyncio.wait_for(r.read(1), timeout=5)
                w.close()
            except (OSError, ssl.SSLError, asyncio.TimeoutError):
                pass

        for f in prefix:
            await send(f, "sensor")
        if restart:
            server.close()
            await server.wait_closed()
            if store is not None:
                store.close()
                store = ObservationStateStore(f"{tmp}/obs.db")
            rx = ObservationReceiver({(peer, STREAM): SENSOR}, store=store)
            server = await rx.serve("127.0.0.1", 0, root / "server.pem", root / "server.key", root / "ca.pem")
            port = server.sockets[0].getsockname()[1]
        before = rx.status(peer, STREAM).accepted
        for f in faults:
            await send(f, "sensor" if sender == "sensor" else "other")
        fault_accepted = rx.status(peer, STREAM).accepted - before
        if name == "adjacent reorder":
            fault_accepted -= 1   # the first of the swapped pair is the genuine next frame
        mid = rx.status(peer, STREAM).accepted
        for f in after:
            await send(f, "sensor")
        results[name] = {"fault_accepted": fault_accepted,
                         "genuine_after_accepted": rx.status(peer, STREAM).accepted - mid,
                         "genuine_after_sent": len(after)}
        server.close()
        await server.wait_closed()
        if store is not None:
            store.close()
    return results


def run_unauthenticated():
    results = {}
    for name, prefix, faults, sender, restart, after in scenarios():
        s = SensorStream(STREAM, max_gap=2**64 - 1)
        for f in prefix:
            s.accept(f, expected_sensor=SENSOR)
        if restart:
            s = SensorStream(STREAM, max_gap=2**64 - 1)
        acc = 0
        for f in faults:
            try:
                s.accept(f, expected_sensor=SENSOR)
                acc += 1
            except ProtocolError:
                pass
        if name == "adjacent reorder":
            acc -= 1
        ok = 0
        for f in after:
            try:
                s.accept(f, expected_sensor=SENSOR)
                ok += 1
            except ProtocolError:
                pass
        results[name] = {"fault_accepted": acc, "genuine_after_accepted": ok, "genuine_after_sent": len(after)}
    return results


async def main():
    root = pathlib.Path(tempfile.mkdtemp())
    make_ca(root, "ca")
    make_cert(root, "server", "ca", "DNS:localhost")
    for n in ("sensor", "other"):
        make_cert(root, n, "ca")
    peer = hashlib.sha256(ssl.PEM_cert_to_DER_cert((root / "sensor.pem").read_text())).hexdigest()
    out = {"U": run_unauthenticated(),
           "A": await run_authenticated(root, peer, False),
           "AD": await run_authenticated(root, peer, True)}
    with open(sys.argv[1], "w") as f:
        json.dump(out, f, indent=1)
    for name in out["U"]:
        print(f"{name:<45}" + "  ".join(
            f"{k}: fault {out[k][name]['fault_accepted']}, genuine {out[k][name]['genuine_after_accepted']}/{GENUINE_AFTER}"
            for k in ("U", "A", "AD")))


if __name__ == "__main__":
    asyncio.run(main())
