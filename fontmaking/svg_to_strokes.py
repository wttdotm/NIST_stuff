#!/usr/bin/env python3

from __future__ import annotations

import sys
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import convolve
from skimage.morphology import skeletonize
import cairosvg
from PyQt5 import QtCore, QtGui, QtWidgets


NEIGHBOR_OFFSETS = [
    (-1, -1), (-1, 0), (-1, 1),
    (0, -1),           (0, 1),
    (1, -1),  (1, 0),  (1, 1),
]


# ----------------------------
# Geometry / colors
# ----------------------------

def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def lerp(a, b, t):
    return a + (b - a) * t


def color_gradient(t: float):
    t = clamp(t, 0.0, 1.0)
    stops = [
        (0.00, (59, 76, 192)),
        (0.25, (68, 170, 229)),
        (0.50, (89, 206, 143)),
        (0.75, (245, 210, 75)),
        (1.00, (220, 60, 60)),
    ]
    for i in range(len(stops) - 1):
        t0, c0 = stops[i]
        t1, c1 = stops[i + 1]
        if t0 <= t <= t1:
            local = 0.0 if t1 == t0 else (t - t0) / (t1 - t0)
            return tuple(int(round(lerp(c0[j], c1[j], local))) for j in range(3))
    return stops[-1][1]


def path_length(points):
    if len(points) < 2:
        return 0.0
    total = 0.0
    for a, b in zip(points[:-1], points[1:]):
        total += math.dist(a, b)
    return total


def simplify_polyline(points, epsilon=1.5):
    if len(points) <= 2:
        return points[:]

    def point_line_distance(p, a, b):
        ax, ay = a
        bx, by = b
        px, py = p
        dx = bx - ax
        dy = by - ay
        if dx == 0 and dy == 0:
            return math.dist(p, a)
        t = ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)
        t = clamp(t, 0.0, 1.0)
        proj = (ax + t * dx, ay + t * dy)
        return math.dist(p, proj)

    first = points[0]
    last = points[-1]
    max_dist = -1.0
    index = -1

    for i in range(1, len(points) - 1):
        d = point_line_distance(points[i], first, last)
        if d > max_dist:
            max_dist = d
            index = i

    if max_dist > epsilon:
        left = simplify_polyline(points[: index + 1], epsilon)
        right = simplify_polyline(points[index:], epsilon)
        return left[:-1] + right
    else:
        return [first, last]


# ----------------------------
# Rasterization / thresholding
# ----------------------------

def render_svg_rgba(svg_path: Path, size: int) -> Image.Image:
    png_bytes = cairosvg.svg2png(
        url=str(svg_path),
        output_width=size,
        output_height=size,
        background_color=None,
    )
    from io import BytesIO
    return Image.open(BytesIO(png_bytes)).convert("RGBA")


def image_to_binary(img_rgba: Image.Image, threshold=245):
    arr = np.array(img_rgba)
    rgb = arr[..., :3]
    alpha = arr[..., 3]
    gray = (
        0.2126 * rgb[..., 0] +
        0.7152 * rgb[..., 1] +
        0.0722 * rgb[..., 2]
    )
    fg = (alpha > 10) & (gray < threshold)
    return fg


# ----------------------------
# Skeleton graph extraction
# ----------------------------

def skeleton_points_to_graph(skel: np.ndarray):
    ys, xs = np.nonzero(skel)
    pixels = set(zip(xs.tolist(), ys.tolist()))
    neighbors = defaultdict(set)
    for x, y in pixels:
        for dy, dx in NEIGHBOR_OFFSETS:
            nx, ny = x + dx, y + dy
            if (nx, ny) in pixels:
                neighbors[(x, y)].add((nx, ny))
    degree_map = {p: len(neighbors[p]) for p in pixels}
    return pixels, neighbors, degree_map


def ordered_chain_from_start(start, next_node, neighbors, stop_nodes):
    chain = [start, next_node]
    prev = start
    cur = next_node
    while True:
        if cur in stop_nodes and cur != start:
            break
        nxts = [n for n in neighbors[cur] if n != prev]
        if len(nxts) == 0:
            break
        if len(nxts) > 1:
            break
        nxt = nxts[0]
        chain.append(nxt)
        prev, cur = cur, nxt
    return chain


def extract_stroke_paths(skel: np.ndarray, min_points=3, min_length=8.0):
    pixels, neighbors, degree_map = skeleton_points_to_graph(skel)
    stop_nodes = {p for p, d in degree_map.items() if d != 2}
    visited_edges = set()
    paths = []

    def edge_key(a, b):
        return tuple(sorted((a, b)))

    for start in stop_nodes:
        for n in neighbors[start]:
            ek = edge_key(start, n)
            if ek in visited_edges:
                continue
            chain = ordered_chain_from_start(start, n, neighbors, stop_nodes)
            for a, b in zip(chain[:-1], chain[1:]):
                visited_edges.add(edge_key(a, b))
            if len(chain) >= min_points and path_length(chain) >= min_length:
                paths.append(chain)

    remaining = set()
    for p in pixels:
        for n in neighbors[p]:
            ek = edge_key(p, n)
            if ek not in visited_edges:
                remaining.add(p)
                remaining.add(n)

    seen_loop_nodes = set()
    for start in list(remaining):
        if start in seen_loop_nodes or degree_map.get(start) != 2:
            continue
        nbrs = list(neighbors[start])
        if len(nbrs) != 2:
            continue

        loop = [start]
        prev = start
        cur = nbrs[0]
        while True:
            loop.append(cur)
            seen_loop_nodes.add(cur)
            nxts = [n for n in neighbors[cur] if n != prev]
            if len(nxts) == 0:
                break
            nxt = nxts[0]
            visited_edges.add(edge_key(prev, cur))
            prev, cur = cur, nxt
            if cur == start:
                loop.append(cur)
                break
            if cur in loop[:-1]:
                break
        if len(loop) >= min_points and path_length(loop) >= min_length:
            paths.append(loop)

    normalized = []
    for pts in paths:
        if len(pts) < 2:
            continue
        if pts[0] != pts[-1] and pts[-1] < pts[0]:
            pts = list(reversed(pts))
        normalized.append(pts)

    normalized.sort(key=path_length, reverse=True)
    return normalized


# ----------------------------
# Drawing
# ----------------------------

def fit_points_to_rect(paths, w, h, margin=20):
    all_pts = [p for path in paths for p in path]
    if not all_pts:
        return []
    xs = [p[0] for p in all_pts]
    ys = [p[1] for p in all_pts]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    src_w = max_x - min_x + 1
    src_h = max_y - min_y + 1
    usable_w = max(1, w - 2 * margin)
    usable_h = max(1, h - 2 * margin)
    scale = min(usable_w / src_w, usable_h / src_h)
    tx = (w - src_w * scale) / 2.0 - min_x * scale
    ty = (h - src_h * scale) / 2.0 - min_y * scale
    out = []
    for pts in paths:
        out.append([(x * scale + tx, y * scale + ty) for x, y in pts])
    return out


def pil_to_qpixmap(img: Image.Image) -> QtGui.QPixmap:
    if img.mode != "RGBA":
        img = img.convert("RGBA")
    data = img.tobytes("raw", "RGBA")
    qimg = QtGui.QImage(data, img.width, img.height, QtGui.QImage.Format_RGBA8888)
    return QtGui.QPixmap.fromImage(qimg.copy())


def rgba_with_checkerboard(img_rgba: Image.Image) -> Image.Image:
    w, h = img_rgba.size
    bg = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    arr = np.array(bg)
    tile = 24
    for y in range(0, h, tile):
        for x in range(0, w, tile):
            if ((x // tile) + (y // tile)) % 2 == 0:
                arr[y:y+tile, x:x+tile] = [238, 238, 238, 255]
            else:
                arr[y:y+tile, x:x+tile] = [252, 252, 252, 255]
    bg = Image.fromarray(arr, mode="RGBA")
    return Image.alpha_composite(bg, img_rgba)


def make_preview(original_rgba: Image.Image,
                 paths,
                 canvas_size: int,
                 stroke_width: float,
                 simplify_epsilon: float,
                 show_points: bool,
                 transparent_bg: bool):
    orig = original_rgba.resize((canvas_size, canvas_size), Image.Resampling.LANCZOS)
    if not transparent_bg:
        orig_left = rgba_with_checkerboard(orig)
    else:
        orig_left = orig.copy()

    from PIL import ImageDraw
    if transparent_bg:
        right = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    else:
        right = Image.new("RGBA", (canvas_size, canvas_size), (255, 255, 255, 255))
    draw = ImageDraw.Draw(right, "RGBA")

    fitted = fit_points_to_rect(paths, canvas_size, canvas_size, margin=24)

    for i, pts in enumerate(fitted):
        t = 0.0 if len(fitted) <= 1 else i / (len(fitted) - 1)
        color = color_gradient(t)
        alpha = 242
        simple = simplify_polyline(pts, epsilon=simplify_epsilon)
        if len(simple) >= 2:
            draw.line(simple, fill=(color[0], color[1], color[2], alpha), width=max(1, int(round(stroke_width))))
            if show_points:
                sx, sy = simple[0]
                r = max(2, int(round(stroke_width * 0.28)))
                draw.ellipse((sx-r, sy-r, sx+r, sy+r), fill=(color[0], color[1], color[2], 255))

    if not transparent_bg:
        right_disp = right
    else:
        right_disp = right

    combined = Image.new("RGBA", (canvas_size * 2, canvas_size), (245, 245, 245, 255) if not transparent_bg else (0, 0, 0, 0))
    combined.alpha_composite(orig_left, (0, 0))
    combined.alpha_composite(right_disp, (canvas_size, 0))
    return combined


# ----------------------------
# UI
# ----------------------------

class ImageLabel(QtWidgets.QLabel):
    def __init__(self):
        super().__init__()
        self.setAlignment(QtCore.Qt.AlignCenter)
        self.setMinimumSize(600, 400)
        self.setStyleSheet("QLabel { background: #ddd; border: 1px solid #bbb; }")
        self._pixmap = None

    def setPixmap(self, pm: QtGui.QPixmap):
        self._pixmap = pm
        self._refresh_scaled()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._refresh_scaled()

    def _refresh_scaled(self):
        if self._pixmap is None:
            return
        scaled = self._pixmap.scaled(
            self.size(),
            QtCore.Qt.KeepAspectRatio,
            QtCore.Qt.SmoothTransformation,
        )
        super().setPixmap(scaled)


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self, svg_path: Path):
        super().__init__()
        self.setWindowTitle("SVG Stroke Preview")
        self.svg_path = svg_path
        self.original_rgba = None
        self._recompute_timer = QtCore.QTimer(self)
        self._recompute_timer.setSingleShot(True)
        self._recompute_timer.timeout.connect(self.recompute_preview)

        self._build_ui()
        self.load_svg(svg_path)
        self.recompute_preview()

    def _build_ui(self):
        root = QtWidgets.QWidget()
        self.setCentralWidget(root)
        outer = QtWidgets.QHBoxLayout(root)

        controls = QtWidgets.QVBoxLayout()
        outer.addLayout(controls, 0)

        self.preview_label = ImageLabel()
        outer.addWidget(self.preview_label, 1)

        open_btn = QtWidgets.QPushButton("Open SVG…")
        open_btn.clicked.connect(self.choose_svg)
        controls.addWidget(open_btn)

        self.threshold_slider = self._add_slider(controls, "Threshold", 1, 255, 245)
        self.analysis_size_slider = self._add_slider(controls, "Analysis size", 256, 2048, 1200, step=64)
        self.min_points_slider = self._add_slider(controls, "Min points", 2, 30, 3)
        self.min_length_slider = self._add_slider(controls, "Min length", 1, 200, 10)
        self.stroke_width_slider = self._add_slider(controls, "Stroke width", 1, 30, 8)
        self.simplify_slider = self._add_slider(controls, "Simplify ×100", 0, 500, 125)

        self.transparent_checkbox = QtWidgets.QCheckBox("Transparent background")
        self.transparent_checkbox.setChecked(False)
        self.transparent_checkbox.stateChanged.connect(self.queue_recompute)
        controls.addWidget(self.transparent_checkbox)

        self.show_points_checkbox = QtWidgets.QCheckBox("Show start dots")
        self.show_points_checkbox.setChecked(True)
        self.show_points_checkbox.stateChanged.connect(self.queue_recompute)
        controls.addWidget(self.show_points_checkbox)

        self.status = QtWidgets.QLabel("")
        self.status.setWordWrap(True)
        controls.addWidget(self.status)
        controls.addStretch(1)

        self.resize(1500, 900)

    def _add_slider(self, parent_layout, label, minv, maxv, initial, step=1):
        box = QtWidgets.QGroupBox(label)
        v = QtWidgets.QVBoxLayout(box)
        value_label = QtWidgets.QLabel(str(initial))
        slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        slider.setMinimum(minv)
        slider.setMaximum(maxv)
        slider.setValue(initial)
        slider.setSingleStep(step)
        slider.valueChanged.connect(lambda val, lab=value_label: lab.setText(str(val)))
        slider.valueChanged.connect(self.queue_recompute)
        v.addWidget(value_label)
        v.addWidget(slider)
        parent_layout.addWidget(box)
        return slider

    def choose_svg(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Open SVG", str(self.svg_path.parent), "SVG Files (*.svg)")
        if path:
            self.load_svg(Path(path))
            self.recompute_preview()

    def load_svg(self, svg_path: Path):
        self.svg_path = svg_path
        size = self.analysis_size_slider.value()
        try:
            self.original_rgba = render_svg_rgba(svg_path, size)
            self.status.setText(f"Loaded: {svg_path}")
        except Exception as e:
            self.original_rgba = None
            self.status.setText(f"Failed to load SVG: {e}")

    def queue_recompute(self):
        self._recompute_timer.start(120)

    def recompute_preview(self):
        if self.original_rgba is None:
            return

        analysis_size = self.analysis_size_slider.value()
        if self.original_rgba.width != analysis_size:
            try:
                self.original_rgba = render_svg_rgba(self.svg_path, analysis_size)
            except Exception as e:
                self.status.setText(f"Failed to rerender SVG: {e}")
                return

        threshold = self.threshold_slider.value()
        min_points = self.min_points_slider.value()
        min_length = float(self.min_length_slider.value())
        stroke_width = float(self.stroke_width_slider.value())
        simplify_epsilon = self.simplify_slider.value() / 100.0
        show_points = self.show_points_checkbox.isChecked()
        transparent_bg = self.transparent_checkbox.isChecked()

        try:
            binary = image_to_binary(self.original_rgba, threshold=threshold)
            if binary.sum() == 0:
                self.status.setText("No foreground found. Lower threshold.")
                return

            skel = skeletonize(binary)
            paths = extract_stroke_paths(
                skel,
                min_points=min_points,
                min_length=min_length,
            )

            preview = make_preview(
                original_rgba=self.original_rgba,
                paths=paths,
                canvas_size=analysis_size,
                stroke_width=stroke_width,
                simplify_epsilon=simplify_epsilon,
                show_points=show_points,
                transparent_bg=transparent_bg,
            )
            pm = pil_to_qpixmap(preview)
            self.preview_label.setPixmap(pm)
            self.status.setText(
                f"{self.svg_path.name} | paths: {len(paths)} | foreground px: {int(binary.sum())} | size: {analysis_size}"
            )
        except Exception as e:
            self.status.setText(f"Processing failed: {e}")


def main():
    if len(sys.argv) < 2:
        print("Usage: python svg_stroke_preview_ui.py input.svg")
        sys.exit(1)

    svg_path = Path(sys.argv[1]).expanduser().resolve()
    if not svg_path.exists():
        print(f"File not found: {svg_path}")
        sys.exit(1)

    app = QtWidgets.QApplication(sys.argv)
    win = MainWindow(svg_path)
    win.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
