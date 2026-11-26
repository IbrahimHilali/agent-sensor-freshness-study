"""MSP draft v0.1 binary frame codec. Network byte order.

Header: magic(4), version(1), flags(1), header_length(2),
payload_length(4), stream_id(8), sequence(8), capture_time_ns(8),
schema_id(4). Header length is 40 bytes. Extensions are NOT supported.
"""
from dataclasses import dataclass
import struct

MAGIC = b"MSP1"
VERSION = 1
HEADER = struct.Struct("!4sBBHIQQQI")
MAX_PAYLOAD = 1024 * 1024
ALLOWED_FLAGS = 0

class ProtocolError(ValueError):
    pass

@dataclass(frozen=True)
class Frame:
    stream_id: int
    sequence: int
    capture_time_ns: int
    schema_id: int
    payload: bytes
    flags: int = 0

def encode(frame: Frame) -> bytes:
    if not isinstance(frame.payload, bytes):
        raise ProtocolError("payload must be bytes")
    if len(frame.payload) > MAX_PAYLOAD:
        raise ProtocolError("payload exceeds limit")
    if frame.flags != ALLOWED_FLAGS:
        raise ProtocolError("unsupported flags")
    try:
        head = HEADER.pack(MAGIC, VERSION, frame.flags, HEADER.size,
                           len(frame.payload), frame.stream_id, frame.sequence,
                           frame.capture_time_ns, frame.schema_id)
    except (struct.error, OverflowError) as exc:
        raise ProtocolError("invalid field range") from exc
    return head + frame.payload

def decode(data: bytes) -> Frame:
    if len(data) < HEADER.size:
        raise ProtocolError("truncated header")
    magic, version, flags, header_len, payload_len, stream, seq, ts, schema = HEADER.unpack_from(data)
    if magic != MAGIC or version != VERSION:
        raise ProtocolError("unsupported magic/version")
    if flags != ALLOWED_FLAGS or header_len != HEADER.size:
        raise ProtocolError("unsupported flags/extensions")
    if payload_len > MAX_PAYLOAD:
        raise ProtocolError("payload exceeds limit")
    if len(data) != HEADER.size + payload_len:
        raise ProtocolError("truncated frame or trailing bytes")
    return Frame(stream, seq, ts, schema, bytes(data[HEADER.size:]), flags)
