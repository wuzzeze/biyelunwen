"""
论文图片统一字体配置模块
中文宋体 + 英文 Times New Roman + 数学 STIX
仅统一字体，不覆盖字号（各脚本自行控制字号）
"""
import matplotlib.pyplot as plt


def apply_thesis_font():
    """仅统一字体，不覆盖字号"""
    plt.rcParams.update({
        'font.family': 'serif',
        'font.serif': ['STSong', 'Songti SC', 'SimSun', 'Times New Roman'],
        'mathtext.fontset': 'stix',
        'axes.unicode_minus': False,
    })
