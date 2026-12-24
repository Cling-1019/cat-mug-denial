import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            set_px(x, y, color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                set_px(x, y, color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def polygon(points, color):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(int(x1 + (y - y1) * (x2 - x1) / (y2 - y1)))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(nodes[i], nodes[i + 1] + 1):
                set_px(x, y, color)


def thick_line(x0, y0, x1, y1, r, color):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        circle(int(x0 + (x1 - x0) * i / steps), int(y0 + (y1 - y0) * i / steps), r, color)


def save_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


WALL = (244, 231, 214)
TABLE = (150, 102, 64)
GREY = (128, 134, 142)
DARK = (52, 54, 60)
WHITE = (255, 252, 246)
PINK = (242, 176, 168)
COFFEE = (104, 62, 34)
RED = (198, 64, 58)


def draw():
    rect(0, 0, W, H, WALL)
    circle(850, 170, 90, (255, 216, 150))
    rect(0, 720, W, H, TABLE)
    rect(0, 700, W, 724, (110, 72, 42))
    # window light
    polygon([(120, 80), (420, 80), (300, 700), (60, 700)], (250, 240, 218))
    # cat body sitting calmly, tail curled
    thick_line(250, 800, 140, 720, 34, GREY)
    thick_line(140, 720, 170, 620, 30, GREY)
    ellipse(430, 690, 210, 180, GREY)
    ellipse(430, 735, 130, 120, WHITE)
    polygon([(285, 330), (330, 150), (430, 290)], GREY)
    polygon([(575, 330), (530, 150), (430, 290)], GREY)
    polygon([(315, 295), (338, 200), (398, 275)], PINK)
    polygon([(545, 295), (522, 200), (462, 275)], PINK)
    ellipse(430, 410, 195, 175, GREY)
    for x in (360, 430, 500):
        thick_line(x, 250, x, 310, 9, DARK)
    # wide innocent eyes looking away from the mug
    circle(360, 405, 42, WHITE)
    circle(500, 405, 42, WHITE)
    circle(345, 405, 20, DARK)
    circle(485, 405, 20, DARK)
    circle(338, 397, 7, WHITE)
    circle(478, 397, 7, WHITE)
    polygon([(415, 470), (445, 470), (430, 490)], PINK)
    thick_line(430, 490, 430, 508, 4, DARK)
    thick_line(430, 508, 405, 520, 4, DARK)
    thick_line(430, 508, 455, 520, 4, DARK)
    for dy in (-18, 0, 18):
        thick_line(300, 470 + dy, 190, 455 + dy * 2, 4, DARK)
        thick_line(560, 470 + dy, 670, 455 + dy * 2, 4, DARK)
    ellipse(325, 505, 42, 25, PINK)
    ellipse(535, 505, 42, 25, PINK)
    # front paws neatly together
    ellipse(380, 855, 58, 30, WHITE)
    ellipse(485, 855, 58, 30, WHITE)
    # toppled mug and spill
    ellipse(790, 845, 190, 52, COFFEE)
    ellipse(700, 875, 120, 34, COFFEE)
    polygon([(760, 700), (900, 740), (870, 850), (730, 810)], RED)
    ellipse(770, 755, 34, 62, (226, 96, 88))
    ellipse(770, 755, 20, 44, COFFEE)
    thick_line(880, 760, 950, 720, 14, RED)
    thick_line(950, 720, 935, 800, 14, RED)
    for x, y, r in [(640, 820, 16), (610, 860, 11), (920, 880, 13), (960, 840, 9)]:
        circle(x, y, r, COFFEE)
    # one suspicious paw print in the coffee
    ellipse(665, 838, 18, 14, (80, 46, 24))
    for dx in (-22, -8, 8, 22):
        circle(665 + dx, 815, 7, (80, 46, 24))


def main():
    draw()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    save_png(os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
