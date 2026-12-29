# -*- coding: utf-8 -*-
"""
IconForge 核心處理模塊（純 Pillow，不依賴 UI）

改進點：
  1. 自動網格檢測：通過行/列投影找真實分格邊界，解決非標準 n*n 拼圖
     的網格錯位問題
  2. 階梯降採樣：逐級折半縮小，顯著降低小尺寸幀的鋸齒
  3. 超採樣母版：以 1024 畫布構圖，再逐級降到目標尺寸
"""
from __future__ import annotations

import io
import struct
from pathlib import Path
from typing import Iterable, Sequence

from PIL import Image, ImageChops, ImageFilter

ALL_SIZES = [256, 128, 96, 64, 48, 40, 32, 24, 20, 16]
DEFAULT_SIZES = [256, 128, 64, 48, 32, 24, 16]
MASTER = 1024


# --------------------------------------------------------------------------
# 底色估算
# --------------------------------------------------------------------------
def estimate_bg(im: Image.Image) -> tuple[int, int, int]:
    """從圖片四邊採樣，量化後取衆數作爲底色。"""
    rgb = im.convert("RGB")
    w, h = rgb.size
    if w == 0 or h == 0:
        return (0, 0, 0)
    px = rgb.load()
    step_x = max(1, w // 96)
    step_y = max(1, h // 96)
    buckets: dict[tuple[int, int, int], int] = {}

    def add(c):
        key = (c[0] // 8 * 8, c[1] // 8 * 8, c[2] // 8 * 8)
        buckets[key] = buckets.get(key, 0) + 1

    for x in range(0, w, step_x):
        add(px[x, 0])
        add(px[x, h - 1])
    for y in range(0, h, step_y):
        add(px[0, y])
        add(px[w - 1, y])

    return max(buckets.items(), key=lambda kv: kv[1])[0]


def _diff_mask(im: Image.Image, tol: int) -> Image.Image:
    """返回與底色差異超過 tol 的像素掩膜（含原圖透明區）。"""
    rgb = im.convert("RGB")
    bg = estimate_bg(im)
    bgimg = Image.new("RGB", rgb.size, tuple(bg))
    diff = ImageChops.difference(rgb, bgimg)
    m = ImageChops.lighter(
        ImageChops.lighter(diff.getchannel(0), diff.getchannel(1)),
        diff.getchannel(2),
    )
    mask = m.point(lambda v: 255 if v > tol else 0)

    src_alpha = im.convert("RGBA").getchannel("A")
    if src_alpha.getextrema()[0] < 255:
        am = src_alpha.point(lambda v: 255 if v > 16 else 0)
        mask = ImageChops.lighter(mask, am)
    return mask


# --------------------------------------------------------------------------
# 自動網格檢測
# --------------------------------------------------------------------------
def _find_bands(proj: Sequence[int], min_ratio: float, max_bands: int) -> list[tuple[int, int]]:
    n = len(proj)
    if n == 0:
        return []
    mx = max(proj)
    if mx <= 0:
        return []
    thr = max(1, int(mx * 0.02))

    bands: list[tuple[int, int]] = []
    start = None
    for i, v in enumerate(proj):
        if v > thr:
            if start is None:
                start = i
        else:
            if start is not None:
                bands.append((start, i))
                start = None
    if start is not None:
        bands.append((start, n))

    minlen = max(2, int(n * min_ratio))
    bands = [b for b in bands if b[1] - b[0] >= minlen]
    if not bands or len(bands) > max_bands:
        return []
    return bands


def _bands_to_cells(bands: list[tuple[int, int]], n: int) -> list[tuple[int, int]]:
    """把圖形包圍帶擴展成連續格子，保證切出的每格等寬且覆蓋全圖。"""
    if not bands:
        return []
    cells = []
    for i, (s, e) in enumerate(bands):
        left = 0 if i == 0 else (bands[i - 1][1] + s) // 2
        right = n if i == len(bands) - 1 else (e + bands[i + 1][0]) // 2
        cells.append((max(0, left), min(n, right)))
    return cells


def detect_grid(im: Image.Image, tol: int = 32, min_ratio: float = 0.05,
                max_bands: int = 24) -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:
    """
    檢測拼圖網格。返回 (row_cells, col_cells)，均爲像素區間列表。
    檢測失敗返回 ([], [])，調用方應回退到等分切分。
    """
    mask = _diff_mask(im, tol)
    w, h = mask.size
    px = mask.load()

    row_proj = [sum(1 for x in range(w) if px[x, y]) for y in range(h)]
    col_proj = [sum(1 for y in range(h) if px[x, y]) for x in range(w)]

    row_bands = _find_bands(row_proj, min_ratio, max_bands)
    col_bands = _find_bands(col_proj, min_ratio, max_bands)

    if not row_bands or not col_bands:
        return ([], [])

    return (_bands_to_cells(row_bands, h), _bands_to_cells(col_bands, w))


# --------------------------------------------------------------------------
# 去背 + 白化
# --------------------------------------------------------------------------
def make_transparent(im: Image.Image, tol: int = 40) -> tuple[Image.Image, tuple[int, int, int]]:
    rgba = im.convert("RGBA")
    bg = estimate_bg(rgba)
    mask = _diff_mask(rgba, tol)

    lo = max(1, int(tol * 0.35))
    hi = max(lo + 1, tol)
    rgb = rgba.convert("RGB")
    bgimg = Image.new("RGB", rgb.size, tuple(bg))
    diff = ImageChops.difference(rgb, bgimg)
    m = ImageChops.lighter(
        ImageChops.lighter(diff.getchannel(0), diff.getchannel(1)),
        diff.getchannel(2),
    )

    def curve(v: int) -> int:
        if v <= lo:
            return 0
        if v >= hi:
            return 255
        return int(255 * (v - lo) / (hi - lo))

    alpha = m.point(curve)
    src_alpha = rgba.getchannel("A")
    if src_alpha.getextrema()[0] < 255:
        alpha = ImageChops.multiply(alpha, src_alpha)

    out = rgb.convert("RGBA")
    out.putalpha(alpha)
    return out, bg


def recolor(im_rgba: Image.Image, rgb) -> Image.Image:
    """把所有可見像素換成指定墨色，只保留原本的透明輪廓。"""
    r, g, b = (int(rgb[0]), int(rgb[1]), int(rgb[2]))
    out = Image.new("RGBA", im_rgba.size, (r, g, b, 0))
    out.putalpha(im_rgba.getchannel("A"))
    return out


def whiten(im_rgba: Image.Image) -> Image.Image:
    return recolor(im_rgba, (255, 255, 255))


def blacken(im_rgba: Image.Image) -> Image.Image:
    return recolor(im_rgba, (0, 0, 0))


def trim_alpha(im_rgba: Image.Image, threshold: int = 8) -> Image.Image:
    mask = im_rgba.getchannel("A").point(lambda v: 255 if v > threshold else 0)
    bb = mask.getbbox()
    return im_rgba.crop(bb) if bb else im_rgba


# --------------------------------------------------------------------------
# 構圖與縮放
# --------------------------------------------------------------------------
def compose_canvas(im_rgba: Image.Image, canvas: int = MASTER, ratio: float = 0.70) -> Image.Image:
    """圖形居中放到正方形透明畫布，最大邊佔 canvas*ratio。"""
    g = trim_alpha(im_rgba)
    bbox = g.getchannel("A").getbbox()
    out = Image.new("RGBA", (canvas, canvas), (255, 255, 255, 0))
    if not bbox:
        return out

    target = max(1, int(round(canvas * ratio)))
    w, h = g.size
    scale = target / max(w, h)
    nw = max(1, int(round(w * scale)))
    nh = max(1, int(round(h * scale)))
    g = g.resize((nw, nh), Image.LANCZOS)

    out.paste(g, ((canvas - nw) // 2, (canvas - nh) // 2), g)
    return out


def resize_ladder(im: Image.Image, target: int) -> Image.Image:
    """逐級折半降採樣，避免一次性大比例縮放產生的鋸齒與振鈴。"""
    cur = im
    while cur.width // 2 >= target:
        nw = cur.width // 2
        cur = cur.resize((nw, nw), Image.LANCZOS)
    if cur.width != target:
        cur = cur.resize((target, target), Image.LANCZOS)
    return cur


def soften_edges(im: Image.Image, radius: float = 0.5) -> Image.Image:
    """對 alpha 通道做輕微高斯模糊，柔化硬邊，進一步削弱鋸齒。"""
    if radius <= 0:
        return im
    a = im.getchannel("A").filter(ImageFilter.GaussianBlur(radius))
    out = im.copy()
    out.putalpha(a)
    return out


def make_frame(master: Image.Image, size: int, soften: bool = True) -> Image.Image:
    """
    生成目標尺寸幀。

    採用逐級折半的階梯降採樣：每一級只縮小一半，讓 LANCZOS 在每一步都
    只處理小比例縮放，避免一次性大比例縮小產生的鋸齒與振鈴。階梯走完後
    如仍有零頭，再補一次直接縮放。

    soften 開啓時對 alpha 通道做一次極輕的高斯模糊，半徑按目標尺寸固定
    爲亞像素量級（0.25~0.4px），僅用於削平階梯邊緣的硬跳變，不會讓圖形
    發虛。
    """
    if master.size == (size, size):
        return master.copy()

    cur = master
    while cur.width // 2 >= size:
        nw = cur.width // 2
        cur = cur.resize((nw, nw), Image.LANCZOS)
    if cur.width != size:
        cur = cur.resize((size, size), Image.LANCZOS)

    if soften:
        radius = 0.4 if size >= 48 else 0.25
        a = cur.getchannel("A").filter(ImageFilter.GaussianBlur(radius))
        cur.putalpha(a)

    return cur


# --------------------------------------------------------------------------
# ICO / PNG 寫出
# --------------------------------------------------------------------------
def _bmp_frame(im: Image.Image) -> bytes:
    im = im.convert("RGBA")
    w, h = im.size
    px = im.load()

    xor = bytearray(w * h * 4)
    i = 0
    for y in range(h - 1, -1, -1):
        for x in range(w):
            r, g, b, a = px[x, y]
            xor[i] = b
            xor[i + 1] = g
            xor[i + 2] = r
            xor[i + 3] = a
            i += 4

    stride = ((w + 31) // 32) * 4
    and_mask = bytearray(stride * h)
    for row in range(h):
        y = h - 1 - row
        base = row * stride
        for x in range(w):
            if px[x, y][3] == 0:
                and_mask[base + (x >> 3)] |= 0x80 >> (x & 7)

    header = struct.pack("<IiiHHIIiiII", 40, w, h * 2, 1, 32, 0,
                         len(xor) + len(and_mask), 0, 0, 0, 0)
    return header + bytes(xor) + bytes(and_mask)


def write_ico(path: str | Path, master: Image.Image,
              sizes: Sequence[int] = DEFAULT_SIZES, soften: bool = True) -> Path:
    """256 用 PNG 壓縮幀，其餘用 32bpp BMP 幀，兼容性最佳。"""
    path = Path(path)
    frames: list[tuple[int, bytes]] = []

    for s in sorted({int(x) for x in sizes if 0 < int(x) <= 256}, reverse=True):
        im = make_frame(master, s, soften)
        if s >= 256:
            buf = io.BytesIO()
            im.save(buf, format="PNG", optimize=True)
            data = buf.getvalue()
        else:
            data = _bmp_frame(im)
        frames.append((s, data))

    if not frames:
        raise ValueError("no valid sizes")

    offset = 6 + 16 * len(frames)
    entries = bytearray()
    for s, data in frames:
        dim = 0 if s >= 256 else s
        entries += struct.pack("<BBBBHHII", dim, dim, 0, 0, 1, 32, len(data), offset)
        offset += len(data)

    with open(path, "wb") as f:
        f.write(struct.pack("<HHH", 0, 1, len(frames)))
        f.write(entries)
        for _, data in frames:
            f.write(data)
    return path


def write_png(path: str | Path, master: Image.Image, size: int = 256,
              soften: bool = True) -> Path:
    path = Path(path)
    make_frame(master, size, soften).save(path, format="PNG", optimize=True)
    return path


# --------------------------------------------------------------------------
# 切分與流水線
# --------------------------------------------------------------------------
def slice_grid(im: Image.Image, rows: int, cols: int, gutter: int = 0) -> list[Image.Image]:
    """等分切分。"""
    w, h = im.size
    rows = max(1, rows)
    cols = max(1, cols)
    cw, ch = w / cols, h / rows
    tiles = []
    for r in range(rows):
        for c in range(cols):
            x0 = int(round(c * cw)) + gutter
            y0 = int(round(r * ch)) + gutter
            x1 = int(round((c + 1) * cw)) - gutter
            y1 = int(round((r + 1) * ch)) - gutter
            x0, y0 = max(0, x0), max(0, y0)
            x1 = min(w, max(x0 + 1, x1))
            y1 = min(h, max(y0 + 1, y1))
            tiles.append(im.crop((x0, y0, x1, y1)))
    return tiles


def slice_by_cells(im: Image.Image, row_cells, col_cells,
                   gutter: int = 0) -> list[Image.Image]:
    """按檢測出的真實格子區間切分。"""
    w, h = im.size
    tiles = []
    for y0, y1 in row_cells:
        for x0, x1 in col_cells:
            a = min(w, max(0, x0 + gutter))
            b = min(h, max(0, y0 + gutter))
            c = max(a + 1, min(w, x1 - gutter))
            d = max(b + 1, min(h, y1 - gutter))
            tiles.append(im.crop((a, b, c, d)))
    return tiles


def render_tile(tile: Image.Image, tol: int = 40, do_transparent: bool = True,
                ink=None, canvas: int = MASTER,
                ratio: float = 0.70) -> Image.Image:
    """
    單格渲染。

    ink 為墨色：(r, g, b) 指定色／None 表示維持原色。
    舊版以布林值代表「是否轉純白」，此處仍相容：True 視同純白、
    False 視同保留原色。
    """
    im = tile.convert("RGBA")
    if do_transparent:
        im, _ = make_transparent(im, tol)
    if isinstance(ink, bool):
        ink = (255, 255, 255) if ink else None
    if ink is not None:
        im = recolor(im, ink)
    return compose_canvas(im, canvas, ratio)


def build_tiles(src: Image.Image, rows: int, cols: int, gutter: int = 0,
                auto_grid: bool = True, tol: int = 32,
                row_cells=None, col_cells=None) -> list[Image.Image]:
    """統一入口：優先用已檢測的格子，否則重新檢測，最後回退等分。"""
    if auto_grid:
        if row_cells is None or col_cells is None:
            row_cells, col_cells = detect_grid(src, tol)
        if row_cells and col_cells:
            return slice_by_cells(src, row_cells, col_cells, gutter)
    return slice_grid(src, rows, cols, gutter)