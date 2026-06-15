#!/bin/bash
# ============================================================
# 东南大学校庆论文 完整编译脚本
# 使用方法：cd xiaoqing_paper && bash build.sh
# ============================================================

set -e

echo "=========================================="
echo "  开始编译论文..."
echo "=========================================="

# 第1步：首次 xelatex 编译（生成 .aux 文件）
echo "[1/4] 第一次 xelatex 编译..."
xelatex -interaction=nonstopmode main.tex > /dev/null 2>&1
echo "  ✅ 完成"

# 第2步：bibtex 处理参考文献
echo "[2/4] bibtex 处理参考文献..."
bibtex main > /dev/null 2>&1 || true
echo "  ✅ 完成"

# 第3步：第二次 xelatex（解析参考文献引用）
echo "[3/4] 第二次 xelatex 编译..."
xelatex -interaction=nonstopmode main.tex > /dev/null 2>&1
echo "  ✅ 完成"

# 第4步：第三次 xelatex（解析交叉引用）
echo "[4/4] 第三次 xelatex 编译..."
xelatex -interaction=nonstopmode main.tex > /dev/null 2>&1
echo "  ✅ 完成"

echo ""
echo "=========================================="
echo "  ✅ 编译成功！输出文件：main.pdf"
echo "=========================================="
