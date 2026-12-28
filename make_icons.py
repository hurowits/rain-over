"""Draws the Home Screen icons (a raindrop with clock hands). Standard library only."""
import struct
import zlib

BLUE, YELLOW, WHITE, INK = (29, 95, 208), (255, 208, 46), (255, 255, 255), (28, 26, 16)


def clamp(v):
    return max(0.0, min(1.0, v))


def half_width(y):
    """Half the drop's width at height y, on a 512 canvas."""
    if y >= 298:
        return max(0.0, 110**2 - (y - 298) ** 2) ** 0.5 if y <= 408 else -9
    if y < 82:
        return -9
    lo, hi = 0.0, 1.0
    for _ in range(24):
        t = (lo + hi) / 2
        u = 1 - t
        by = u**3 * 82 + 3 * u * u * t * 160 + 3 * u * t * t * 218 + t**3 * 298
        lo, hi = (t, hi) if by < y else (lo, t)
    u = 1 - t
    return 3 * u * u * t * 44 + 3 * u * t * t * 110 + t**3 * 110


def distance(x, y, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = clamp(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy))
    return ((x - ax - t * dx) ** 2 + (y - ay - t * dy) ** 2) ** 0.5


def icon(size, path):
    k = 512 / size
    rows = bytearray()
    for j in range(size):
        y = (j + 0.5) * k
        w = half_width(y)
        rows.append(0)
        for i in range(size):
            x = (i + 0.5) * k
            c = BLUE
            hands = min(distance(x, y, 256, 232, 256, 300), distance(x, y, 256, 300, 300, 330))
            for colour, edge in ((YELLOW, (y - 372 + 158 * x / 512) * 0.95), (WHITE, w - abs(x - 256)), (INK, 12 - hands)):
                a = clamp(edge / k + 0.5)
                c = tuple(p + (q - p) * a for p, q in zip(c, colour))
            rows += bytes(round(v) for v in c)

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)))
        f.write(chunk(b"IDAT", zlib.compress(bytes(rows), 9)) + chunk(b"IEND", b""))


icon(180, "icon-180.png")
icon(512, "icon-512.png")
