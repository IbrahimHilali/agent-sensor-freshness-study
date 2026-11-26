"""Experimental MSP binary framing codec. No network/security claims."""
from .codec import Frame, ProtocolError, encode, decode
__all__ = ["Frame", "ProtocolError", "encode", "decode"]
