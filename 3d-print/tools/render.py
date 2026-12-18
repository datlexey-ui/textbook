#!/usr/bin/env python3
"""Headless 4-view PNG preview of an STL (matplotlib, no GPU)."""
import sys, numpy as np, trimesh, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

def render(stl, png, title=None):
    m = trimesh.load(stl, force="mesh")
    if len(m.faces) > 60000: m = m.simplify_quadric_decimation(face_count=60000)
    tri = m.triangles; n = m.face_normals
    L = np.array([0.4, -0.5, 0.75]); L /= np.linalg.norm(L)
    sh = 0.35 + 0.65 * np.clip(n @ L, 0, 1)
    col = np.c_[0.95 * sh, 0.55 * sh, 0.15 * sh, np.ones_like(sh)]
    lo, hi = m.bounds; c = (lo + hi) / 2; r = (hi - lo).max() / 2
    fig = plt.figure(figsize=(10, 10))
    for i, (el, az, nm) in enumerate([(25, -60, "iso"), (0, -90, "front"), (0, 0, "side"), (90, -90, "top")]):
        ax = fig.add_subplot(2, 2, i + 1, projection="3d")
        ax.add_collection3d(Poly3DCollection(tri, facecolors=col, edgecolor="none"))
        for s, k in zip("xyz", range(3)): getattr(ax, f"set_{s}lim")(c[k] - r, c[k] + r)
        ax.set_box_aspect((1, 1, 1)); ax.view_init(el, az); ax.set_title(nm); ax.set_axis_off()
    fig.suptitle(title or stl.split("/")[-1] + "  %.1f x %.1f x %.1f mm" % tuple(m.extents))
    fig.tight_layout(); fig.savefig(png, dpi=80); plt.close(fig)

if __name__ == "__main__": render(*sys.argv[1:])
