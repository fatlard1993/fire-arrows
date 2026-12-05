#!/usr/bin/env python3
"""Generate Fire Arrows' mod menu icon: the mod's three arrows, each where it
landed and doing what it carries.

Seen side-on against a clear dusk-blue sky over a strip of grass, with a tower
of two blocks on the right, oak planks on cracked stone bricks. Three arrows
come in on parallel diagonals from the top left, one to each target: the fire
arrow is buried in the planks and they burn round it; the explosive arrow, its
TNT head plain, bursts against the stone in a cloud of the game's explosion
puffs and has bitten a stepped chunk out of its edge; the torch arrow is stuck
in the grass with the torch it carried standing beside it. Fire, a white blast
and a torch, each in its own part of the frame, so the three stay apart at
32px.

Every piece is a real sprite at three icon pixels to a texel - the mod's own
torch_arrow, fire_arrow and explosive_arrow items, vanilla oak planks, cracked
stone bricks, grass block side, torch and fire - with the explosion particles
at one, as a particle sits smaller than a block. The arrows and torch wear a
one pixel dark rim so they never melt into what is behind them. Nothing is
smoothed.

Pure stdlib PNG reader and writer (zlib + struct) so it runs without Pillow,
the same script generated art approach as the rest of the suite.
Deterministic: re-running produces identical bytes. Vanilla pixels are read
straight out of the Minecraft jar.

Usage: python3 generate_icon.py [path/to/minecraft.jar]
"""

import glob
import os
import struct
import sys
import zipfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SIZE = 128
CLEAR = (0, 0, 0, 0)
_JAR = None


def minecraft_version():
    """The version this mod targets, so the art is cut from the same jar the
    mod is built against rather than whatever happens to be cached."""
    path = os.path.join(HERE, "gradle.properties")
    if not os.path.exists(path):
        return None
    for line in open(path):
        key, sep, value = line.partition("=")
        if sep and key.strip() == "minecraft_version":
            return value.strip()
    return None


def find_jar():
    """Loom caches the remapped Minecraft jars after a build; that is where the
    vanilla art comes from. Override with an argument or $MINECRAFT_JAR."""
    global _JAR
    if _JAR:
        return _JAR
    if len(sys.argv) > 1:
        _JAR = sys.argv[1]
        return _JAR
    if os.environ.get("MINECRAFT_JAR"):
        _JAR = os.environ["MINECRAFT_JAR"]
        return _JAR
    cache = os.path.expanduser("~/.gradle/caches/fabric-loom")
    names = ("minecraft-merged.jar", "minecraft-client.jar")
    found = []
    version = minecraft_version()
    if version:
        for name in names:
            found += glob.glob(os.path.join(cache, version, name))
    if not found:
        for name in names:
            found += glob.glob(os.path.join(cache, "*", name))
    if not found:
        sys.exit("no cached Minecraft jar found: build the mod once, "
                 "or pass a jar path as the first argument")
    _JAR = max(found, key=os.path.getmtime)
    return _JAR


def vanilla(name):
    """Read assets/minecraft/textures/<name> out of the vanilla jar."""
    with zipfile.ZipFile(find_jar()) as jar:
        return decode_png(jar.read("assets/minecraft/textures/" + name))


def own(path):
    """Read one of the mod's own textures."""
    with open(os.path.join(HERE, path), "rb") as f:
        return decode_png(f.read())


def decode_png(data):
    """Minimal PNG reader: no interlacing, every colour type and bit depth
    vanilla actually ships. Returns rows of RGBA tuples."""
    pos = 8
    idat = b""
    width = height = depth = ctype = None
    palette = trns = None
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if tag == b"IHDR":
            width, height, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", body)
            assert interlace == 0, "interlaced PNG not supported"
        elif tag == b"PLTE":
            palette = body
        elif tag == b"tRNS":
            trns = body
        elif tag == b"IDAT":
            idat += body
        elif tag == b"IEND":
            break

    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    stride = (width * channels * depth + 7) // 8
    step = max(1, (channels * depth) // 8)
    raw = zlib.decompress(idat)
    out = bytearray(stride * height)
    prev = bytearray(stride)
    p = 0
    for y in range(height):
        filt = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        if filt == 1:
            for i in range(step, stride):
                line[i] = (line[i] + line[i - step]) & 0xFF
        elif filt == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif filt == 3:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif filt == 4:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                b = prev[i]
                c = prev[i - step] if i >= step else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        out[y * stride:(y + 1) * stride] = line
        prev = line

    pixels = []
    if depth < 8:
        per = 8 // depth
        mask = (1 << depth) - 1
        for y in range(height):
            base = y * stride
            row = []
            for x in range(width):
                i = x * channels
                value = (out[base + i // per] >> (8 - depth * (i % per + 1))) & mask
                if ctype == 3:
                    r, g, b = palette[value * 3:value * 3 + 3]
                    a = trns[value] if trns and value < len(trns) else 255
                    row.append((r, g, b, a))
                else:
                    # a tRNS chunk on a grey image names one level as clear
                    clear = trns is not None and value == (trns[0] << 8 | trns[1])
                    v = value * 255 // mask
                    row.append((v, v, v, 0 if clear else 255))
            pixels.append(row)
        return pixels

    key = None
    if ctype == 2 and trns and depth == 8:
        key = (trns[1], trns[3], trns[5])
    elif ctype == 0 and trns and depth == 8:
        key = trns[1]
    for y in range(height):
        base = y * stride
        row = []
        for x in range(width):
            i = base + x * channels
            if ctype == 6:
                row.append(tuple(out[i:i + 4]))
            elif ctype == 2:
                rgb = (out[i], out[i + 1], out[i + 2])
                # a tRNS chunk on an RGB image names one colour as clear
                clear = key is not None and rgb == key
                row.append(rgb + (0 if clear else 255,))
            elif ctype == 4:
                row.append((out[i], out[i], out[i], out[i + 1]))
            elif ctype == 0:
                row.append((out[i], out[i], out[i], 0 if out[i] == key else 255))
            else:
                r, g, b = palette[out[i] * 3:out[i] * 3 + 3]
                a = trns[out[i]] if trns and out[i] < len(trns) else 255
                row.append((r, g, b, a))
        pixels.append(row)
    return pixels


def write_png(path, pixels):
    """pixels: rows of RGBA tuples."""
    height = len(pixels)
    width = len(pixels[0])
    raw = b"".join(b"\x00" + b"".join(bytes(px) for px in row) for row in pixels)

    def chunk(tag, body):
        c = tag + body
        return struct.pack(">I", len(body)) + c + struct.pack(">I", zlib.crc32(c))

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%dx%d)" % (path, width, height))


def shade(px, factor):
    return (min(255, int(px[0] * factor)), min(255, int(px[1] * factor)),
            min(255, int(px[2] * factor)), px[3])


def tint(px, colour):
    return (px[0] * colour[0] // 255, px[1] * colour[1] // 255,
            px[2] * colour[2] // 255, px[3])


def crop(tex, u, v, w, h):
    return [row[u:u + w] for row in tex[v:v + h]]


# ---------------------------------------------------------------- the icon

OUT = os.path.join(HERE, "src/main/resources/assets/fire-arrows-justfatlard/icon.png")
TEX = "src/main/resources/assets/fire-arrows-justfatlard/textures/item/"
SKY = (0x5B, 0x6E, 0xA8, 0xFF)
RIM = (0x0E, 0x10, 0x18, 0xFF)
GRASS_TINT = (0x91, 0xBD, 0x59)
K = 3  # icon pixels to a texel, for every block, arrow and torch
B = 16 * K


class Canvas:
    """128px square of sprites pasted at whole-number scales; a later paste
    covers an earlier one only where it is drawn in front (larger depth)."""

    def __init__(self, ground):
        self.px = [[ground] * SIZE for _ in range(SIZE)]
        self.depth = [[None] * SIZE for _ in range(SIZE)]

    def sprite(self, sx, sy, tex, scale, d):
        for v, row in enumerate(tex):
            for u, c in enumerate(row):
                if c[3] == 0:
                    continue
                for j in range(scale):
                    for i in range(scale):
                        x, y = sx + u * scale + i, sy + v * scale + j
                        if 0 <= x < SIZE and 0 <= y < SIZE and (
                                self.depth[y][x] is None or d >= self.depth[y][x]):
                            self.depth[y][x] = d
                            self.px[y][x] = c

    def rimmed_sprite(self, sx, sy, tex, scale, d):
        dark = [[RIM if c[3] else c for c in row] for row in tex]
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            self.sprite(sx + dx, sy + dy, dark, scale, d - 0.5)
        self.sprite(sx, sy, tex, scale, d)


def grey(tex, level):
    """The explosion particles are white; the game tints each one a grey."""
    return [[(level * c[0] // 255, level * c[1] // 255, level * c[2] // 255, c[3])
             for c in row] for row in tex]


def build_icon():
    side = vanilla("block/grass_block_side.png")
    overlay = vanilla("block/grass_block_side_overlay.png")
    grass = [[tint(o, GRASS_TINT) if o[3] else s for s, o in zip(srow, orow)]
             for srow, orow in zip(side, overlay)]
    fire = vanilla("block/fire_0.png")  # an animation strip, one 16px frame under another
    arrow = {n: own(TEX + n + ".png")[::-1]  # flipped, the item points down and right
             for n in ("torch_arrow", "fire_arrow", "explosive_arrow")}

    c = Canvas(SKY)
    ground, tx = 112, 80
    top = ground - 2 * B
    for i in range(-1, 4):
        c.sprite(i * B + 4, ground, grass, K, 10)
    c.sprite(tx, top, vanilla("block/oak_planks.png"), K, 0)
    c.sprite(tx, top + B, vanilla("block/cracked_stone_bricks.png"), K, 0)

    # the blast has bitten a stepped chunk out of the stone's near edge
    by = top + B + 12
    steps = (2, 4, 6, 7, 7, 6, 5, 3, 1)
    y0 = by - len(steps) * K // 2
    for r, w in enumerate(steps):
        for y in range(y0 + r * K, y0 + r * K + K):
            for x in range(tx, tx + w * K):
                c.px[y][x] = SKY
                c.depth[y][x] = None

    # the planks burn where the fire arrow went in
    fy = top + 22
    c.sprite(tx - 10 * K + 6, fy - 16 * K + 9, crop(fire, 0, 16 * 5, 16, 15), K, 1)

    heads = [(40, ground + K), (tx + 2 * K, fy), (tx - 1, by)]
    for n, (hx, hy) in enumerate(heads):
        name = ("torch_arrow", "fire_arrow", "explosive_arrow")[n]
        c.rimmed_sprite(hx - 15 * K, hy - 15 * K, arrow[name], K, 3 + n * 0.1)

    # the torch the torch arrow carried, set standing on the grass it struck
    c.rimmed_sprite(heads[0][0] + 8 - 8 * K, ground - B, vanilla("block/torch.png"), K, 2)

    # the explosive arrow going off: the game's explosion puffs over the hit
    for dx, dy, frame, level in ((-34, -14, 5, 230), (-22, -22, 3, 250),
                                 (-38, 0, 3, 215), (-26, -6, 4, 245)):
        puff = vanilla("particle/explosion_%d.png" % frame)
        c.sprite(tx + dx, by + dy, grey(puff, level), 1, 12)
    return c.px


if __name__ == "__main__":
    write_png(OUT, build_icon())
