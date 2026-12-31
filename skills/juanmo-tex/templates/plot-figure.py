#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""试卷题图模板（matplotlib + numpy）。

复制本文件到构建目录，改参数即可；不要在卷子目录里现编一次性脚本。

    python3.15 plot-figure.py function 008.png
    python3.15 plot-figure.py conic    012.png
    python3.15 plot-figure.py solid    019.png

输出文件名用三位题号（008.png = 第 8 题的图，同题多图 012a.png/012b.png），
直接写在 .tex 所在文件夹里，不要建 `图/` 子目录；TeX 里就写
\\includegraphics[width=…cm]{008.png}，只给文件名、不带路径前缀（见 SKILL.md R14）。

（本机用 python3.15：它已装 numpy 与 matplotlib。没有该解释器的机器按
python3.15 → python3 → python 顺序试，取第一个能 import 成功的。）

固定约定
--------
1. 图宽 = 最终印刷宽度（cm），字号固定 10.5pt（五号）。插图时按脚本末尾打印的
   width 1:1 放入，图内文字与卷面文字同大，不靠 TeX 缩放。
2. 400 dpi、白底、无边框、无网格；bbox_inches="tight" 自动裁白边。
3. 中文用宋体（SimSun），数学用 mathtext `$...$`（STIX / Times 风格：斜体字母、正体数字）；一个 text
   里不要把中文和公式混排，分两句写。
4. 函数图、圆锥曲线一律 `set_aspect("equal")`，否则椭圆会画圆、抛物线会变形。
5. 立体几何不用 mplot3d，用斜二测投影把三维点压成二维点手画：虚实线、折角、
   字母位置都可控，和教辅的画法一致。**画前先逐句读清题干**（点、线、垂直/平行/中点
   关系、要证的结论、要连的辅助线），按题干画，不照原图临摹。
6. 标注样式（与题图示例一致）：
   - 立体几何字母斜体外侧：P 左上、A 左下、B 右下、C 右侧，被遮挡/体内顶点（D）放点右上方；
     体内点/中点（E、O）先画实心小黑点，E 在点右上、O 在点正下方标字母；
     可见棱粗实线、不可见棱与辅助线细虚线，粗细对比明显。
   - 坐标轴与函数图象：x 轴右端箭头右下方标 x，y 轴顶端箭头左上方标 y，原点左下方标 O；
     曲线比坐标轴粗；与轴的交点/截距直接标数值（如 $-1$、$3$）在轴下方，不加黑点。
"""

import sys
import math

import matplotlib

matplotlib.use("Agg")  # 无 GUI 环境必须，pyplot 之前设置
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["SimSun", "Songti SC", "Noto Serif CJK SC", "DejaVu Serif"],
    "mathtext.fontset": "stix",  # Times 风格：斜体字母、正体数字，与题图示例一致
    "axes.unicode_minus": False,
    "font.size": 10.5,
    "figure.facecolor": "white",
    "savefig.facecolor": "white",
    "savefig.dpi": 300,
    "lines.linewidth": 1.0,
    "lines.dash_capstyle": "butt",
})

DASH = (0, (4, 2.6))  # 虚线节奏，卷面统一用这一个


# --------------------------------------------------------------------------- #
# 公共工具
# --------------------------------------------------------------------------- #
def new_ax(width_cm, xlim, ylim, aspect="equal"):
    """画布尺寸按数据范围算，保证 1:1 等比例且不留白。

    等比例时画布高宽比必须等于数据高宽比，否则 set_aspect 会把画布压窄、
    输出宽度小于 width_cm。所以先定 xlim/ylim，再建画布。
    """
    ratio = (ylim[1] - ylim[0]) / (xlim[1] - xlim[0])
    fig, ax = plt.subplots(figsize=(width_cm / 2.54, width_cm * ratio / 2.54))
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)  # 去掉默认页边距
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect(aspect)
    ax.axis("off")
    return fig, ax


def draw_axes(ax, xlim, ylim, xlabel="$x$", ylabel="$y$", origin="$O$"):
    """带箭头的坐标轴；轴过原点（0 不在范围内时贴边）。"""
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    x0, x1 = xlim
    y0, y1 = ylim
    arrow = dict(arrowstyle="-|>", lw=1.0, color="black", shrinkA=0, shrinkB=0,
                 mutation_scale=7)
    if y0 < 0 < y1:
        ax.annotate("", xy=(x1, 0), xytext=(x0, 0), arrowprops=arrow)
        # x 标在右端箭头右下方（示例口径）
        ax.annotate(xlabel, xy=(x1, 0), xytext=(2, -3), textcoords="offset points",
                    ha="left", va="top")
    if x0 < 0 < x1:
        ax.annotate("", xy=(0, y1), xytext=(0, y0), arrowprops=arrow)
        # y 标在顶端箭头左上方（示例口径）
        ax.annotate(ylabel, xy=(0, y1), xytext=(-3, 2), textcoords="offset points",
                    ha="right", va="bottom")
    if origin:
        # O 标在原点左下方（示例口径）
        ax.annotate(origin, xy=(0, 0), xytext=(-3, -3), textcoords="offset points",
                    ha="right", va="top")


def label(ax, xy, text, offset=(0, 0), **kw):
    """点标注：默认从点向外偏移，避免压线。"""
    ax.annotate(text, xy=xy, xytext=offset, textcoords="offset points",
                ha=kw.pop("ha", "center"), va=kw.pop("va", "center"), **kw)


def dot(ax, xy, size=3.0):
    ax.plot([xy[0]], [xy[1]], "o", ms=size, mfc="black", mec="black", zorder=5)


def save(fig, path, dpi=400):
    """保存并打印建议的 LaTeX 宽度（按 dpi 换算，1:1 印刷）。"""
    fig.savefig(path, dpi=dpi, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    px_h, px_w = plt.imread(path).shape[:2]  # 读回像素尺寸，反推印刷宽度
    print(f"OK  {path}  {px_w}x{px_h} px  ->  \\includegraphics[width={px_w / dpi * 2.54:.2f}cm]{{{path}}}")


# --------------------------------------------------------------------------- #
# 1. 函数图象
# --------------------------------------------------------------------------- #
def fig_function(path, width_cm=6.4):
    xlim, ylim = (-2.6, 2.6), (-2.9, 2.9)
    fig, ax = new_ax(width_cm, xlim, ylim)
    draw_axes(ax, xlim, ylim)

    f = lambda t: t ** 3 - 3 * t
    x = np.linspace(-2.02, 2.02, 800)
    ax.plot(x, f(x), color="black", lw=1.6, solid_capstyle="round")

    # 与坐标轴的交点/零点直接标数值、不加黑点（示例口径）：
    # label(ax, (-1, 0), "$-1$", (0, -4), va="top")
    # 需要字母的关键点：先 dot() 再 label()，字母外偏不压曲线
    for name, p, off in [("$A$", (-1, 2), (-6, 6)),
                         ("$B$", (1, -2), (7, -2))]:
        dot(ax, p)
        label(ax, p, name, off)
    save(fig, path)


# --------------------------------------------------------------------------- #
# 2. 圆锥曲线
# --------------------------------------------------------------------------- #
def fig_conic(path, width_cm=8.8):
    a, b, c = 5.0, 3.0, 4.0
    xlim, ylim = (-6.6, 6.6), (-4.4, 4.4)
    fig, ax = new_ax(width_cm, xlim, ylim)
    draw_axes(ax, xlim, ylim)

    t = np.linspace(0, 2 * np.pi, 720)
    ax.plot(a * np.cos(t), b * np.sin(t), color="black", lw=1.5)

    # 直线 l: y = k(x - x0)，与椭圆联立求交点，不要拿眼睛估坐标
    k, x0 = 1.0, c

    def intersect(k, x0):
        A = b ** 2 + a ** 2 * k ** 2
        B = -2 * a ** 2 * k ** 2 * x0
        C = a ** 2 * (k ** 2 * x0 ** 2 - b ** 2)
        xs = np.roots([A, B, C])
        pts = [(float(xi), float(k * (xi - x0))) for xi in xs]
        return sorted(pts, key=lambda p: -p[1])  # 上、下

    (Ax, Ay), (Bx, By) = intersect(k, x0)
    lx = np.array([xlim[0] + 0.2, xlim[1] - 0.2])
    ax.plot(lx, k * (lx - x0), color="black", lw=1.0)
    label(ax, (lx[-1], k * (lx[-1] - x0)), "$l$", (-2, 6), ha="right")

    for name, p, off in [("$F_1$", (-c, 0), (-4, -12)),
                         ("$F_2$", (c, 0), (4, -12)),
                         ("$A$", (Ax, Ay), (8, 2)),
                         ("$B$", (Bx, By), (6, -8))]:
        dot(ax, p)
        label(ax, p, name, off)
    save(fig, path)


# --------------------------------------------------------------------------- #
# 3. 立体几何（斜二测投影）
# --------------------------------------------------------------------------- #
def project(p, k=0.5, deg=45.0):
    """(x, y, z) -> 平面点；y 为进深，斜二测取 1/2 长、45°。"""
    r = math.radians(deg)
    x, y, z = p
    return np.array([x + k * y * math.cos(r), z + k * y * math.sin(r)])


def edge(ax, P, Q, dashed=False):
    x = [P[0], Q[0]]
    y = [P[1], Q[1]]
    if dashed:
        ax.plot(x, y, color="black", lw=0.85, ls=DASH, zorder=1)
    else:
        ax.plot(x, y, color="black", lw=1.5, solid_capstyle="round", zorder=3)


def right_angle(ax, O, U, V, size=0.16):
    """在 O 点、沿 OU 与 OV 两个方向画直角符号（二维近似）。"""
    O, U, V = map(np.asarray, (O, U, V))
    u = (U - O) / np.linalg.norm(U - O)
    v = (V - O) / np.linalg.norm(V - O)
    p1 = O + size * u
    p2 = O + size * (u + v)
    p3 = O + size * v
    ax.plot([p1[0], p2[0], p3[0]], [p1[1], p2[1], p3[1]], color="black", lw=0.8, zorder=4)


def fig_solid(path, width_cm=6.0):
    # 正四棱锥 P-ABCD：底面边长 2、高 √3；A 左前、B 右前、C 右后、D 左后
    A3, B3 = (-1, -1, 0), (1, -1, 0)
    C3, D3 = (1, 1, 0), (-1, 1, 0)
    P3 = (0, 0, math.sqrt(3))
    O3 = (0, 0, 0)
    E3 = ((P3[0] + A3[0]) / 2, (P3[1] + A3[1]) / 2, (P3[2] + A3[2]) / 2)

    A, B, C, D, P, O, E = (project(q) for q in (A3, B3, C3, D3, P3, O3, E3))

    # 先按图形范围定画布，再画线（等比例，四周只留一点余量）
    allp = np.array([A, B, C, D, P])
    xlim = (allp[:, 0].min() - 0.43, allp[:, 0].max() + 0.43)
    ylim = (allp[:, 1].min() - 0.34, allp[:, 1].max() + 0.40)
    fig, ax = new_ax(width_cm, xlim, ylim)

    # 底面：AB、BC、DA 是轮廓线画实线；CD 被锥体挡住画虚线
    for U, V in ((A, B), (B, C), (D, A)):
        edge(ax, U, V)
    edge(ax, C, D, dashed=True)
    edge(ax, A, C, dashed=True)
    edge(ax, B, D, dashed=True)
    # 侧棱与高
    for U in (A, B, C, D):
        edge(ax, P, U)
    edge(ax, P, O, dashed=True)
    # 辅助线 BE、CE 在体内，虚线
    edge(ax, B, E, dashed=True)
    edge(ax, C, E, dashed=True)
    # 直角：PO ⊥ 底面，标在 O 处（沿 OA 与 OP）
    right_angle(ax, O, A, P)

    # 体内点 / 中点先画实心黑点，再标字母（E 在点右上、O 在点正下）
    dot(ax, E)
    dot(ax, O)

    # 字母位置按示例口径：P 左上、A 左下、B 右下、C 右侧、D 放点右上方；不压线不压点
    for name, q, off, ha, va in [("$A$", A, (-3, -7), "right", "top"),
                                 ("$B$", B, (4, -7), "left", "top"),
                                 ("$C$", C, (7, 1), "left", "center"),
                                 ("$D$", D, (5, 4), "left", "bottom"),
                                 ("$P$", P, (-4, 4), "right", "bottom"),
                                 ("$O$", O, (0, -8), "center", "top"),
                                 ("$E$", E, (5, 3), "left", "bottom")]:
        label(ax, q, name, off, ha=ha, va=va)

    save(fig, path)


MODES = {"function": fig_function, "conic": fig_conic, "solid": fig_solid}

if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in MODES:
        print(__doc__)
        sys.exit(2)
    MODES[sys.argv[1]](sys.argv[2])
