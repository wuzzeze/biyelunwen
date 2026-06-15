#!/usr/bin/env python3
"""
频域分片与 Fourier-KAN 投影模块结构图 v4
- 中文宋体，英文 STIX (Times New Roman)
- 箭头方案：折线段 + 终点三角形箭头，视觉上为一个整体
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import numpy as np

# ============ 字体配置 ============
from figure_style import apply_thesis_font
apply_thesis_font()

# ============ 配色 ============
BLUE_FILL = '#dae8fc'; BLUE_BORDER = '#6c8ebf'
ORANGE_FILL = '#ffe6cc'; ORANGE_BORDER = '#d79b00'
GREEN_FILL = '#d5e8d4'; GREEN_BORDER = '#82b366'
YELLOW_FILL = '#fff2cc'; YELLOW_BORDER = '#d6b656'
PURPLE_FILL = '#e1d5e7'; PURPLE_BORDER = '#9673a6'
GRAY_FILL = '#f5f5f5'; GRAY_BORDER = '#666666'
TEXT_COLOR = '#333333'; MATH_COLOR = '#1a5276'

# ============ 辅助函数 ============
def draw_box(ax, x, y, w, h, text, fc, ec, fs=9, fw='bold', tc=TEXT_COLOR, lw=1.5, zorder=2):
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06",
                          facecolor=fc, edgecolor=ec, linewidth=lw, zorder=zorder)
    ax.add_patch(box)
    ax.text(x + w/2, y + h/2, text, ha='center', va='center',
            fontsize=fs, fontweight=fw, color=tc, zorder=zorder+1)

def _make_arrow(ax, x1, y1, x2, y2, color='#555', lw=1.2):
    """用简单的线段+三角形头绘制箭头，确保箭头不嵌入方块"""
    # 箭头头部长度（数据坐标）
    head_len = 0.12
    head_width = 0.10
    # 计算方向
    dx = x2 - x1
    dy = y2 - y1
    length = (dx**2 + dy**2)**0.5
    if length < 0.01:
        return
    # 单位方向向量
    ux = dx / length
    uy = dy / length
    # 线段从起点到箭头根部
    line_x2 = x2 - ux * head_len
    line_y2 = y2 - uy * head_len
    ax.plot([x1, line_x2], [y1, line_y2], color=color, lw=lw, solid_capstyle='round', zorder=3)
    # 三角形箭头头部：3 个顶点
    # 尖端在 (x2, y2)，底边在 (line_x2, line_y2) 处展开
    px = -uy * head_width * 0.5  # 垂直于方向的偏移
    py = ux * head_width * 0.5
    tri = plt.Polygon([(x2, y2),
                        (line_x2 + px, line_y2 + py),
                        (line_x2 - px, line_y2 - py)],
                       closed=True, facecolor=color, edgecolor=color, lw=0.5, zorder=4)
    ax.add_patch(tri)

def arrow_straight(ax, x1, y1, x2, y2, color='#555', lw=1.2):
    """直线箭头"""
    _make_arrow(ax, x1, y1, x2, y2, color=color, lw=lw)

def arrow_fork_down(ax, x_src, y_src, targets, color='#555', lw=1.2):
    """一分多箭头（向下分叉）"""
    mid_y = max(t[1] for t in targets) + 0.35
    ax.plot([x_src, x_src], [y_src, mid_y], color=color, lw=lw, solid_capstyle='round', zorder=2)
    xs = [t[0] for t in targets]
    ax.plot([min(xs), max(xs)], [mid_y, mid_y], color=color, lw=lw, solid_capstyle='round', zorder=2)
    for tx, ty in targets:
        _make_arrow(ax, tx, mid_y, tx, ty, color=color, lw=lw)

def arrow_merge_down(ax, sources, x_dst, y_dst, color='#555', lw=1.2):
    """多合一箭头（向下汇聚）"""
    mid_y = y_dst + 0.35
    for sx, sy in sources:
        ax.plot([sx, sx], [sy, mid_y], color=color, lw=lw, solid_capstyle='round', zorder=2)
    xs = [s[0] for s in sources]
    ax.plot([min(xs), max(xs)], [mid_y, mid_y], color=color, lw=lw, solid_capstyle='round', zorder=2)
    _make_arrow(ax, x_dst, mid_y, x_dst, y_dst, color=color, lw=lw)

def draw_spectrum(ax, x, y, w, h, color='#6c8ebf', n_bars=8):
    np.random.seed(42)
    heights = np.array([0.9, 0.6, 0.8, 0.3, 0.5, 0.2, 0.4, 0.15])[:n_bars]
    bar_w = w / (n_bars * 1.5)
    for i, bh in enumerate(heights):
        bx = x + i * (w / n_bars)
        ax.bar(bx + bar_w/2, bh * h, bar_w, bottom=y, color=color, edgecolor='#555',
               linewidth=0.4, zorder=3, alpha=0.8)

def draw_wave(ax, x, y, w, h, color='#6c8ebf', n_cycles=3, lw=0.8):
    t = np.linspace(0, n_cycles * 2 * np.pi, 80)
    xs = x + t / (n_cycles * 2 * np.pi) * w
    ys = y + h/2 + np.sin(t) * h * 0.4
    ax.plot(xs, ys, color=color, linewidth=lw, zorder=3)

# ============ 创建画布 ============
fig, ax = plt.subplots(1, 1, figsize=(15, 9.5), dpi=150)
ax.set_xlim(-0.5, 15)
ax.set_ylim(1.5, 11.5)
ax.set_aspect('equal')
ax.axis('off')

# ============ 布局参数 ============
BW = 3.0
BH = 0.6

# ============================================================
# 左半部分：FrequencyPatching
# ============================================================
LCX = 3.2

left_box = FancyBboxPatch((-0.2, 1.8), 6.8, 9.2,
                           boxstyle="round,pad=0.12",
                           facecolor='#fafcff', edgecolor=BLUE_BORDER,
                           linewidth=1.5, linestyle='--', zorder=0)
ax.add_patch(left_box)
ax.text(0.1, 10.7, '频域分片模块',
        fontsize=11, fontweight='bold', color=BLUE_BORDER)

# Level 0: 输入
y0 = 10.0
ax.text(LCX, y0 + 0.4, r'输入  $\mathbf{x} \in \mathbb{R}^{N \times T}$',
        ha='center', fontsize=10, fontweight='bold', color=TEXT_COLOR)
for i, c in enumerate(['#4472c4', '#5b9bd5', '#70b0e0']):
    draw_wave(ax, LCX - 1.3, y0 - 0.05 + i*0.12, 2.6, 0.14, color=c, n_cycles=3+i)

# 箭头 → FFT（从波形底部 → FFT 顶边）
arrow_straight(ax, LCX, y0 - 0.2, LCX, y0 - 1.15 + BH)

# Level 1: FFT
y1 = y0 - 1.15
draw_box(ax, LCX - BW/2, y1, BW, BH, '快速傅里叶变换 (FFT)', BLUE_FILL, BLUE_BORDER, fs=9)

# Level 2: 实部 + 虚部
y2 = y1 - 1.4
rw = 2.2; rh = 0.85
rx_left = LCX - rw - 0.3
rx_right = LCX + 0.3
left_cx = rx_left + rw/2
right_cx = rx_right + rw/2

# 分叉箭头：FFT底边 → 实部/虚部顶边
arrow_fork_down(ax, LCX, y1, [(left_cx, y2 + rh), (right_cx, y2 + rh)])

# 实部框
draw_box(ax, rx_left, y2, rw, rh, '', BLUE_FILL, BLUE_BORDER, lw=1.2)
ax.text(left_cx, y2 + rh - 0.18, '实部', ha='center', fontsize=9,
        fontweight='bold', color='#2e75b6')
draw_spectrum(ax, rx_left + 0.2, y2 + 0.1, rw - 0.4, rh * 0.5, color='#4472c4')
ax.text(left_cx, y2 - 0.22,
        r'$\mathbf{X}_{real} \in \mathbb{R}^{N \times T}$',
        ha='center', fontsize=8, color=MATH_COLOR)

# 虚部框
draw_box(ax, rx_right, y2, rw, rh, '', '#e8f0fe', '#4a6fa5', lw=1.2)
ax.text(right_cx, y2 + rh - 0.18, '虚部', ha='center', fontsize=9,
        fontweight='bold', color='#2e75b6')
draw_spectrum(ax, rx_right + 0.2, y2 + 0.1, rw - 0.4, rh * 0.5, color='#5b9bd5')
ax.text(right_cx, y2 - 0.22,
        r'$\mathbf{X}_{imag} \in \mathbb{R}^{N \times T}$',
        ha='center', fontsize=8, color=MATH_COLOR)

# Level 3: Unfold
y3 = y2 - 1.3
draw_box(ax, LCX - BW/2, y3, BW, BH, '滑动窗口分片 (Unfold)', YELLOW_FILL, YELLOW_BORDER, fs=9)

# 汇聚箭头：实部底边 → Unfold顶边
arrow_merge_down(ax, [(left_cx, y2), (right_cx, y2)], LCX, y3 + BH)

# Level 4: Patches
y4 = y3 - 1.35
pw = 2.0; ph = 0.7
left_patch_cx = rx_left + 0.1 + pw/2
right_patch_cx = rx_right + 0.1 + pw/2

# 分叉箭头：Unfold → patches
arrow_fork_down(ax, LCX, y3, [(left_patch_cx, y4 + ph), (right_patch_cx, y4 + ph)])

# 实部 patches
draw_box(ax, rx_left + 0.1, y4, pw, ph, '', YELLOW_FILL, YELLOW_BORDER, lw=1.0)
colors_patch_r = ['#f0c060', '#e8a838', '#f8d888', '#f0c060']
for i in range(4):
    rect = mpatches.Rectangle((rx_left + 0.25 + i*0.42, y4 + 0.12), 0.34, 0.42,
                               facecolor=colors_patch_r[i],
                               edgecolor='#b8860b', linewidth=0.5, zorder=3)
    ax.add_patch(rect)
ax.text(left_patch_cx, y4 - 0.22,
        r'$\mathbf{P}^{R} \in \mathbb{R}^{N \times L \times p}$',
        ha='center', fontsize=8, color=MATH_COLOR)

# 虚部 patches
draw_box(ax, rx_right + 0.1, y4, pw, ph, '', '#e8f0fe', '#4a6fa5', lw=1.0)
colors_patch_i = ['#8ec6f0', '#70b0e0', '#a8d4f4', '#8ec6f0']
for i in range(4):
    rect = mpatches.Rectangle((rx_right + 0.25 + i*0.42, y4 + 0.12), 0.34, 0.42,
                               facecolor=colors_patch_i[i],
                               edgecolor='#4a6fa5', linewidth=0.5, zorder=3)
    ax.add_patch(rect)
ax.text(right_patch_cx, y4 - 0.22,
        r'$\mathbf{P}^{I} \in \mathbb{R}^{N \times L \times p}$',
        ha='center', fontsize=8, color=MATH_COLOR)

# Level 5: 拼接
y5 = y4 - 1.3
draw_box(ax, LCX - BW/2, y5, BW, BH, '拼接 (Concat)', YELLOW_FILL, YELLOW_BORDER, fs=9)

# 汇聚箭头：patches底边 → Concat顶边
arrow_merge_down(ax, [(left_patch_cx, y4), (right_patch_cx, y4)], LCX, y5 + BH)

# 箭头：Concat底边 → Permute顶边
arrow_straight(ax, LCX, y5, LCX, y5 - 1.0 + BH)

# Level 6: 重排
y6 = y5 - 1.0
draw_box(ax, LCX - BW/2, y6, BW, BH, '维度重排 (Permute)', YELLOW_FILL, YELLOW_BORDER, fs=9)
ax.text(LCX, y6 - 0.25,
        r'$\mathbb{R}^{N \times L \times 2p} \to \mathbb{R}^{L \times N \times 2p}$',
        ha='center', fontsize=8, color=MATH_COLOR)

# ============================================================
# 右半部分：FourierKANProjection
# ============================================================
RCX = 11.2

right_box = FancyBboxPatch((7.5, 1.8), 7.0, 9.2,
                            boxstyle="round,pad=0.12",
                            facecolor='#faf5ff', edgecolor=PURPLE_BORDER,
                            linewidth=1.5, linestyle='--', zorder=0)
ax.add_patch(right_box)
ax.text(7.8, 10.7, 'Fourier-KAN 投影',
        fontsize=11, fontweight='bold', color=PURPLE_BORDER)

# 连接虚线
y_conn = y6 + BH/2
conn_right_y = 10.0
ax.plot([LCX + BW/2, 7.1, 7.1], [y_conn, y_conn, conn_right_y + 0.15],
        color='#888', lw=1.2, linestyle=':', zorder=1)
ax.plot([7.1, 7.5], [conn_right_y + 0.15, conn_right_y + 0.15],
        color='#888', lw=1.2, linestyle=':', zorder=1)

# Level R0: 输入
yr0 = 10.0
ax.text(RCX, yr0 + 0.4, r'输入  $\mathbf{P} \in \mathbb{R}^{L \times N \times 2p}$',
        ha='center', fontsize=10, fontweight='bold', color=TEXT_COLOR)

# 分支参数
linear_cx = RCX - 2.0
fourier_cx = RCX + 1.5
lbw = 2.5; lbh = 0.6
fbw = 3.0; fbh = 0.6

yr1 = yr0 - 1.5  # 两个分支框的顶部 y

# 分叉箭头：输入 → 线性分支 / Fourier分支
arrow_fork_down(ax, RCX, yr0 + 0.0, [(linear_cx, yr1 + lbh), (fourier_cx, yr1 + fbh)])

# ---- 线性分支（左） ----
draw_box(ax, linear_cx - lbw/2, yr1, lbw, lbh,
         'Linear$(2p \\to D)$', GRAY_FILL, GRAY_BORDER, fs=9)

yr2_l = yr1 - 1.0
arrow_straight(ax, linear_cx, yr1, linear_cx, yr2_l + 0.35)

ax.text(linear_cx, yr2_l + 0.1,
        r'$\mathbf{h}_{linear}$',
        ha='center', fontsize=9, color=MATH_COLOR, fontweight='bold')

# ---- Fourier 分支（右） ----
# Step 1: 缩放
draw_box(ax, fourier_cx - fbw/2, yr1, fbw, fbh,
         r'缩放  $\mathbf{x} / s$', PURPLE_FILL, PURPLE_BORDER, fs=9, lw=1.2)

yr2_f = yr1 - 1.15
arrow_straight(ax, fourier_cx, yr1, fourier_cx, yr2_f + fbh, color=PURPLE_BORDER)

# Step 2: Fourier 基函数
draw_box(ax, fourier_cx - fbw/2, yr2_f, fbw, fbh,
         r'Fourier 基函数  $\phi(\mathbf{x})$', PURPLE_FILL, PURPLE_BORDER, fs=9, lw=1.2)

yr3_f = yr2_f - 1.15
arrow_straight(ax, fourier_cx, yr2_f, fourier_cx, yr3_f + fbh, color=PURPLE_BORDER)

# Step 3: V
draw_box(ax, fourier_cx - fbw/2, yr3_f, fbw, fbh,
         r'$V$: Linear$(2F \cdot 2p \to r)$', PURPLE_FILL, PURPLE_BORDER, fs=9, lw=1.2)

yr4_f = yr3_f - 1.15
arrow_straight(ax, fourier_cx, yr3_f, fourier_cx, yr4_f + fbh, color=PURPLE_BORDER)

# Step 4: U
draw_box(ax, fourier_cx - fbw/2, yr4_f, fbw, fbh,
         r'$U$: Linear$(r \to D)$', PURPLE_FILL, PURPLE_BORDER, fs=9, lw=1.2)

yr5_f = yr4_f - 0.95
arrow_straight(ax, fourier_cx, yr4_f, fourier_cx, yr5_f + 0.35, color=PURPLE_BORDER)

ax.text(fourier_cx, yr5_f + 0.1,
        r'$\mathbf{h}_{fourier}$',
        ha='center', fontsize=9, color=MATH_COLOR, fontweight='bold')

# ---- 融合 ----
merge_y = min(yr2_l, yr5_f) - 0.7
merge_cx = RCX
circle_r = 0.25

# 汇聚箭头：两分支标签底部 → 融合圆顶部
circle_top = merge_y + 0.25 + circle_r
arrow_merge_down(ax, [(linear_cx, yr2_l), (fourier_cx, yr5_f)],
                 merge_cx, circle_top)

# 融合圆
circle = plt.Circle((merge_cx, merge_y + 0.25), circle_r,
                      facecolor=GREEN_FILL, edgecolor=GREEN_BORDER,
                      linewidth=1.5, zorder=3)
ax.add_patch(circle)
ax.text(merge_cx, merge_y + 0.25, '+', ha='center', va='center',
        fontsize=15, fontweight='bold', color=GREEN_BORDER, zorder=4)
ax.text(merge_cx + 0.4, merge_y + 0.25, '融合',
        ha='left', va='center', fontsize=9, fontweight='bold', color=GREEN_BORDER)

# 箭头 → 输出
yr_out = merge_y - 0.85
arrow_straight(ax, merge_cx, merge_y + 0.25 - circle_r, merge_cx, yr_out + 0.6, color='#82b366')

# 输出框
draw_box(ax, merge_cx - 2.2, yr_out, 4.4, 0.6,
         r'输出  $\mathbf{E} \in \mathbb{R}^{L \times N \times D}$',
         GREEN_FILL, GREEN_BORDER, fs=10, lw=1.8)

# ============ 保存 ============
OUT_DIR = '/Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content'

plt.savefig(f'{OUT_DIR}/freq_patching_module.svg',
            format='svg', bbox_inches='tight', pad_inches=0.15)
plt.savefig(f'{OUT_DIR}/freq_patching_module.pdf',
            format='pdf', bbox_inches='tight', pad_inches=0.15)
plt.close()
print("freq_patching_module.svg generated successfully!")
print("freq_patching_module.pdf generated successfully!")
