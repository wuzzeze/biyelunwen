# 东南大学校庆研究生学术报告会论文

## 项目结构

```
xiaoqing_paper/
├── main.tex              # 主文件
├── content/
│   └── sections.tex      # 正文内容
├── reference.bib         # 参考文献
└── README.md             # 说明文档
```

## 编译方法

### 方法一：XeLaTeX 编译（推荐）

```bash
cd xiaoqing_paper
xelatex main.tex
bibtex main
xelatex main.tex
xelatex main.tex
```

### 方法二：使用 latexmk 自动编译

```bash
latexmk -xelatex main.tex
```

## 导出为 Word 文档

完成 LaTeX 编写后，可使用 Pandoc 导出为 Word：

```bash
pandoc main.tex -o output.docx --reference-doc=template.docx
```

如需保留公式格式，建议使用 Mathpix 或手动在 Word 中插入公式。

## 格式说明

本模板遵循校庆报格式要求：
- 页面：A4 纵向，上下 3cm，左右 2cm
- 正文：五号宋体，双栏排版
- 标题：一级标题四号加粗，二级标题五号加粗
- 表格：三线表，小五号字
- 公式：右对齐编号
