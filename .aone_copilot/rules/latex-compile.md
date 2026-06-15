# Rule: LaTeX 编译验证规则

## 核心要求
每次修改 `.tex` 文件后，必须执行 LaTeX 编译验证，确保修改不会引入语法错误或编译问题。

## 编译命令
```bash
cd /Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master && latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex
```

## 验证标准
- 编译必须成功完成，不能出现 `halt-on-error` 触发的中断
- 检查输出中是否包含 `All targets ... are up-to-date` 或正常的页码输出
- JPEG 分辨率警告（`xdvipdfmx:warning: JPEG: Inconsistent resolution`）可以忽略，不影响最终输出
