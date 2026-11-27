"""Shared workload, payload encoding and consumer-side accounting for the comparative study.

Every configuration uses these functions, so C1/C2/C3 differ only in the transport and in
whether the MSP payload + SensorStream validation is used. See ../PROTOCOL.md.
"""
import json
import math
import random
import struct
import time

from physical_protocols.core import OBSERVATION, Frame, ProtocolError, decode, encode
from physical_protocols.profiles import Observation
from physical_protocols.sensor_stream import SensorStream

SEED = 20261127
WARMUP_S = 2.0
DURATION_S = 10.0
DEADLINE_NS = 10_000_000          # D = 10 ms (pre-registered)
QUEUE_BOUND = 1000
STREAM_ID = 1
SENSOR, UNIT = "imu.accel.x", "m/s2"

# Instrumentation prefix, identical for every configuration and not part of the MSP payload:
# send time (CLOCK_MONOTONIC ns), original trace index, flags (bit0 duplicate, bit1 warm-up, bit2 END)
INSTR = struct.Struct("!qQB")
RAW = struct.Struct("!d")
DUP, WARM, END = 1, 2, 4


def now_ns():
    return time.monotonic_ns()


def trace(rate):
    """Deterministic send schedule: list of (index, value, flags). Same seed for every config."""
    rng = random.Random(SEED)
    n_warm = int(WARMUP_S * rate)
    n = n_warm + int(DURATION_S * rate)
    values = [math.sin(2 * math.pi * 1.3 * i / rate) * 9.81 + rng.gauss(0, 0.05) for i in range(n)]
    order = list(range(n))
    # 0.5% reorder: swap with successor (measured part only)
    i = n_warm
    while i < n - 1:
        if rng.random() < 0.005:
            order[i], order[i + 1] = order[i + 1], order[i]
            i += 2
        else:
            i += 1
    events = []
    for idx in order:
        flags = WARM if idx < n_warm else 0
        events.append((idx, values[idx], flags))
        if idx >= n_warm and rng.random() < 0.01:   # 1% duplicate / replay
            events.append((idx, values[idx], flags | DUP))
    return events, n_warm, n


def payload(mode, idx, value, flags, stamp):
    head = INSTR.pack(stamp, idx, flags)
    if flags & END:
        return head
    if mode == "raw":
        return head + RAW.pack(value)
    if mode in ("native", "json"):   # phase 4/5: plain fields, no MPCC frame ("json": same payload, no check)
        return head + json.dumps({"sensor": SENSOR, "seq": idx, "t": 1_764_000_000_000 + idx,
                                  "value": value, "unit": UNIT}).encode()
    obs = Observation(SENSOR, value, UNIT, 1_764_000_000_000 + idx)  # ms timestamps, monotone in idx
    return head + encode(Frame(OBSERVATION, STREAM_ID, idx, obs.serialize()))


def end_payload():
    return INSTR.pack(now_ns(), 0, END)


class Pacer:
    """Absolute-schedule pacing: sleep when far from the next slot, spin when close."""

    def __init__(self, rate):
        self.period = 1e9 / rate
        self.start = now_ns()
        self.k = 0

    def wait(self):
        target = self.start + int(self.k * self.period)
        self.k += 1
        while True:
            delta = target - now_ns()
            if delta <= 0:
                return
            # sleep(0) still releases the GIL, so client library I/O threads are not starved
            time.sleep((delta - 200_000) / 1e9 if delta > 300_000 else 0)


class NativeStream:
    """Phase 4: the same acceptance rule as SensorStream, on plain message fields (in memory)."""

    def __init__(self):
        self.last_seq = None
        self.last_t = None

    def accept(self, msg):
        if msg.get("sensor") != SENSOR or type(msg.get("seq")) is not int or type(msg.get("t")) is not int:
            raise ProtocolError("invalid observation")
        if self.last_seq is not None and msg["seq"] <= self.last_seq:
            raise ProtocolError("duplicate or out-of-order observation")
        if self.last_t is not None and msg["t"] < self.last_t:
            raise ProtocolError("observation timestamp regression")
        float(msg["value"])
        self.last_seq, self.last_t = msg["seq"], msg["t"]


class Consumer:
    """Records arrivals; applies MSP validation when mode == 'msp'."""

    def __init__(self, mode):
        self.mode = mode
        self.stream = SensorStream(STREAM_ID, max_gap=2**32) if mode == "msp" else None
        self.native = NativeStream() if mode == "native" else None
        self.store = None
        if mode == "durable":   # phase 5: SensorStream + ObservationStateStore (EXTRA), persist before accept counts
            import tempfile
            from physical_protocols.observation_store import ObservationStateStore
            self._tmp = tempfile.mkdtemp()
            self.stream = SensorStream(STREAM_ID, max_gap=2**32)
            self.store = ObservationStateStore(self._tmp + "/obs.db")
        self.records = []        # (latency_ns, idx, flags, accepted)
        self.rejected = 0
        self.done = False

    def on_message(self, data, recv_ns=None):
        recv_ns = recv_ns or now_ns()
        stamp, idx, flags = INSTR.unpack_from(data)
        if flags & END:
            self.done = True
            return
        accepted = True
        if self.native is not None:
            try:
                self.native.accept(json.loads(bytes(data[INSTR.size:])))
            except (ProtocolError, ValueError, TypeError):
                accepted = False
                self.rejected += 1
        elif self.mode == "json":
            json.loads(bytes(data[INSTR.size:]))
        elif self.stream is not None:
            try:
                before = self.stream.status
                self.stream.accept(decode(bytes(data[INSTR.size:])), expected_sensor=SENSOR)
                if self.store is not None:
                    try:
                        self.store.save("bench", STREAM_ID, self.stream.status)
                    except BaseException:
                        self.stream.revert(before)
                        raise
            except ProtocolError:
                accepted = False
                self.rejected += 1
        else:
            RAW.unpack_from(data, INSTR.size)
        self.records.append((recv_ns - stamp, idx, flags, accepted))

    def metrics(self, n_warm, n, rate, wall_s):
        sent_measured = n - n_warm
        lat, seen, invalid, useful, stale = [], set(), 0, 0, 0
        max_idx = -1
        for latency, idx, flags, accepted in self.records:
            if not accepted:
                continue
            valid = idx > max_idx            # in order and not a duplicate
            max_idx = max(max_idx, idx)
            if flags & WARM:
                continue
            lat.append(latency)
            if not valid:
                invalid += 1
                continue
            seen.add(idx)
            if latency > DEADLINE_NS:
                stale += 1
            else:
                useful += 1
        lat.sort()
        received = {idx for _, idx, flags, _ in self.records if not flags & WARM}

        def pct(p):
            if not lat:
                return None
            return lat[min(len(lat) - 1, int(math.ceil(p / 100 * len(lat))) - 1)] / 1e3

        return {
            "rate": rate, "sent": sent_measured, "delivered": len(seen),
            "lost": sent_measured - len(seen), "not_received": sent_measured - len(received), "stale": stale, "invalid_delivered": invalid,
            "rejected": self.rejected, "useful": useful, "useful_fraction": useful / sent_measured,
            "achieved_rate": len(seen) / DURATION_S, "wall_s": wall_s,
            "p50_us": pct(50), "p99_us": pct(99), "p999_us": pct(99.9), "samples": len(lat),
        }


def write(path, result):
    with open(path, "w") as f:
        json.dump(result, f)
