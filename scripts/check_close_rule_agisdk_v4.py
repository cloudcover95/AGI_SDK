#!/usr/bin/env python3
"""Offline close-rule checker for AGI_SDK (stdlib only, no network, no model pull).

Rate 0.05; close rule: sha256(prev || pack || text)[:16].
Flags: mint/socket/layer_one/fetch/ue5_launch all False. Binds nothing (127.0.0.1 only if ever served).
Layer pick: T0 n<512*512, T1 n<1024*1024, else T2 (falls back to T1 if no .so).
"""
import hashlib, random, sys

RATE = 0.05
FLAGS = {"mint": False, "socket": False, "layer_one": False, "fetch": False, "ue5_launch": False}
HOST = "127.0.0.1"


def close(prev: bytes, pack: bytes, text: str) -> str:
    return hashlib.sha256(prev + pack + text.encode()).hexdigest()[:16]


def pick_layer(n: int, have_so: bool = False) -> str:
    if n < 512 * 512:
        return "T0"
    if n < 1024 * 1024:
        return "T1"
    return "T2" if have_so else "T1"


def trit_pack(vals):
    return bytes((v + 1) for v in vals)


def chain(texts, rng):
    prev, out = b"", []
    for t in texts:
        pack = trit_pack([rng.choice((-1, 0, 1)) for _ in range(8)])
        h = close(prev, pack, t)
        out.append((prev, pack, t, h))
        prev = bytes.fromhex(h)
    return out


def selftest() -> int:
    rng = random.Random(7)
    ok = True
    ok &= RATE == 0.05 and not any(FLAGS.values()) and HOST == "127.0.0.1"
    ok &= pick_layer(10) == "T0" and pick_layer(600 * 600) == "T1" and pick_layer(2**21) == "T1" and pick_layer(2**21, True) == "T2"
    for _ in range(500):
        c = chain([str(rng.random()) for _ in range(5)], rng)
        for prev, pack, t, h in c:
            ok &= len(h) == 16 and h == close(prev, pack, t)
        ok &= len({x[3] for x in c}) == 5
    print("selftest", "PASS" if ok else "FAIL", "rate", RATE)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(selftest())
