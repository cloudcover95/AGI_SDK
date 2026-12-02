#!/usr/bin/env python3
"""AGI_SDK close-rule check v5: rate 0.05, close = sha256(prev||pack||text)[:16].
Two independent engines (hashlib one-shot vs incremental) must agree. Offline, stdlib only.
Flags: mint=false socket=false layer_one=false fetch=false ue5_launch=false. Bind 127.0.0.1 only (no server here)."""
import hashlib, random, sys
RATE = 0.05
FLAGS = {"mint": False, "socket": False, "layer_one": False, "fetch": False, "ue5_launch": False}

def close_a(prev: bytes, pack: bytes, text: bytes) -> str:
    return hashlib.sha256(prev + pack + text).hexdigest()[:16]

def close_b(prev: bytes, pack: bytes, text: bytes) -> str:
    h = hashlib.sha256()
    for part in (prev, pack, text):
        h.update(part)
    return h.digest().hex()[:16]

def selftest(n: int = 500) -> int:
    rng = random.Random(5)
    assert RATE == 0.05 and not any(FLAGS.values())
    prev = b""
    for _ in range(n):
        pack = bytes(rng.randrange(3) for _ in range(rng.randrange(1, 64)))
        text = bytes(rng.randrange(256) for _ in range(rng.randrange(0, 64)))
        a, b = close_a(prev, pack, text), close_b(prev, pack, text)
        assert a == b and len(a) == 16
        prev = a.encode()
    return n

if __name__ == "__main__":
    print("ok cases=%d rate=%s" % (selftest(), RATE))
    sys.exit(0)
