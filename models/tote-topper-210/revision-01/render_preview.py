"""Depth-buffered rendering of the real CAD surfaces; called by build_model.py."""

from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def render_scene(items, path, focus=(0.0, 5.0, -20.0), scale=4.1):
    width, height = 1000, 900
    pixels = np.full((height, width, 3), (247, 245, 250), dtype=np.uint8)
    depth = np.full((height, width), -np.inf)
    target = np.array(focus)
    direction = np.array([230.0, -310.0, 210.0]) - target
    direction /= np.linalg.norm(direction)
    right = np.cross([0, 0, 1], direction)
    right /= np.linalg.norm(right)
    up = np.cross(direction, right)
    light = np.array([-0.3, -0.5, 1.0])
    light /= np.linalg.norm(light)
    for part, color in items:
        verts, faces = part.val().tessellate(0.12)
        vertices = np.array([v.toTuple() for v in verts]) - target
        screen = np.column_stack(
            (
                500 + vertices @ right * scale,
                450 - vertices @ up * scale,
                vertices @ direction,
            )
        )
        for face in faces:
            ids = np.array(face)
            a, b, c = screen[ids]
            lo = np.maximum(
                np.floor(np.min([a[:2], b[:2], c[:2]], axis=0)).astype(int), 0
            )
            hi = np.minimum(
                np.ceil(np.max([a[:2], b[:2], c[:2]], axis=0)).astype(int),
                [width - 1, height - 1],
            )
            if np.any(hi < lo):
                continue
            denom = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(denom) < 1e-9:
                continue
            yy, xx = np.mgrid[lo[1] : hi[1] + 1, lo[0] : hi[0] + 1]
            xx = xx + 0.5
            yy = yy + 0.5
            w0 = ((b[1] - c[1]) * (xx - c[0]) + (c[0] - b[0]) * (yy - c[1])) / denom
            w1 = ((c[1] - a[1]) * (xx - c[0]) + (a[0] - c[0]) * (yy - c[1])) / denom
            w2 = 1 - w0 - w1
            z = w0 * a[2] + w1 * b[2] + w2 * c[2]
            region = depth[lo[1] : hi[1] + 1, lo[0] : hi[0] + 1]
            mask = (w0 >= -1e-8) & (w1 >= -1e-8) & (w2 >= -1e-8) & (z > region)
            if not np.any(mask):
                continue
            va, vb, vc = vertices[ids]
            normal = np.cross(vb - va, vc - va)
            normal /= max(np.linalg.norm(normal), 1e-12)
            shade = 0.45 + 0.55 * max(0, float(normal @ light))
            rgb = np.clip(np.array(color) * 255 * shade, 0, 255).astype(np.uint8)
            region[mask] = z[mask]
            pixels[lo[1] : hi[1] + 1, lo[0] : hi[0] + 1][mask] = rgb
    Image.fromarray(pixels).save(path)
