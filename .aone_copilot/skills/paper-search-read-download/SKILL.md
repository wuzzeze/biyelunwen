---
name: paper-search-read-download
version: 0.11.0
description: 支持论文检索、阅读、下载。论文检索（arXiv 通过脚本；ACM 通过浏览器直接操作）。通过 Python 脚本获取 arXiv 论文详情并下载 PDF；对于 ACM dl.acm.org，请直接使用浏览器进行搜索/详情/下载（无登录限制），遇人机验证时用户会配合完成。用户指定了搜索网站后仅在该站操作。当用户需要从 arXiv 或 ACM 搜索/获取/下载论文时使用。 
---
# 使用说明（必读）
arxiv都是给集团的ip加白了，必须使用办公网访问，如果无法下载pdf可以联系作者将ip加入白名单。

## 功能介绍
- arXiv python脚本自动阅读&操作
- ACM 使用浏览器技能+人工验证操作（不稳定）

## 人工访问渠道
- arXiv: [https://arxiv.org](https://arxiv.org)
- ACM Digital Library: [https://dl.acm.org](https://dl.acm.org)

# 论文搜索、详情与下载（arXiv / ACM）

在用户需要从 **arXiv**（https://arxiv.org/）或 **ACM Digital Library**（https://dl.acm.org/）搜索论文、查看阅读详情或下载 PDF 时使用本技能。

- **arXiv**：通过 `skills/paper/scripts/` 下 Python 脚本实现，**返回论文相关结构化数据（JSON）**。
- **ACM**：请**直接使用浏览器操作**（搜索、查看详情、下载），**无登录限制**。若出现人机验证（如 CAPTCHA），用户会配合完成；总共最多等待 5 分钟，每隔3秒钟查看下用户操作结果。

## 渠道区分：根据链接即知用哪个渠道

**用户指定了搜索论文的网站（如 arXiv 或 ACM）后，仅在该网站执行操作，不要尝试其他网站。**

通过 **`--source`** 或 **用户提供的链接** 区分渠道：

| 渠道 | 链接特征 | 使用方式 |
|------|----------|----------|
| **arXiv** | `arxiv.org/abs/`、`arxiv.org/pdf/` | 脚本：搜索 / 详情 / 下载 PDF |
| **ACM** | `dl.acm.org/doi/`、`dl.acm.org/action/doSearch` | **浏览器直接操作**：打开链接进行搜索/详情/下载，无登录限制；人机验证时用户配合 |

**ACM 操作流程**：使用浏览器打开链接后，若出现人工验证（如 CAPTCHA），**总共最多等待 5 分钟，每隔3秒钟查看下用户操作结果**。

- 若用户给出的是 **链接**：脚本会根据链接自动选择 arXiv 或 ACM；ACM 时脚本只返回供浏览器打开的 URL 与提示文案。
- 若用户只给关键词或 ID：用 `--source arxiv`（默认）或 `--source acm` 指定渠道；`--source acm` 时脚本返回供浏览器打开的 URL，请直接使用浏览器操作，遇人机验证时用户会配合。

---

## 1. 搜索论文

- **arXiv**：使用 `scripts/search_papers.py`，输出 JSON。
- **ACM**：脚本返回 **search_url**。请**直接使用浏览器打开 search_url 进行搜索**（无登录限制）；遇人机验证时用户会配合，总共最多等待 5 分钟，每隔3秒钟查看下用户操作结果。

**命令**：
```bash
python skills/paper/scripts/search_papers.py -q "查询词" [--source arxiv|acm] [其他选项]
```

**常用参数**（仅 arXiv 实际参与请求；ACM 时仅用 `-q` 与 `--source acm` 生成链接）：
- `-q` / `--query`：搜索表达式（必填）
- `--source`：`arxiv`（默认）或 `acm`。`acm` 时只返回浏览器链接与提示。
- `--max-results`：arXiv 返回条数，默认 10
- `--start`：分页偏移，默认 0
- `--sort-by`：**arXiv**：`relevance` \| `lastUpdatedDate` \| `submittedDate`；**ACM**：仅用于生成带排序参数的 search_url（如 `latest`）
- `--sort-order`：`ascending` \| `descending`（仅 arXiv）
- `--page-size`：ACM 生成链接时每页条数 10/20/50（可选）
- `-o` / `--output`：输出 JSON 文件路径（可选）

**示例**：
```bash
# arXiv 搜索（与网页 https://arxiv.org/search/?query=vision+transformer 对应）
python skills/paper/scripts/search_papers.py -q "vision transformer" --source arxiv --max-results 5

# ACM：返回 search_url，直接使用浏览器打开搜索（无登录限制，人机验证时用户配合）
python skills/paper/scripts/search_papers.py -q "vision transformer" --source acm
```

**返回**：arXiv 为 JSON 数组（`title`、`authors`、`summary`、`pdf_url`、`abstract_url`、`arxiv_id` 等）。ACM 为单条对象，含 `search_url` 与 `message`（请直接使用浏览器打开进行搜索，无登录限制，人机验证时用户配合）。

---

## 2. 查看阅读详情

- **arXiv**：使用 `scripts/get_paper_detail.py`，根据 ID 或链接获取详情，输出 JSON。
- **ACM**：脚本返回 **abstract_url**。请**直接使用浏览器打开 abstract_url 查看详情**（无登录限制）；遇人机验证时用户会配合，总共最多等待 5 分钟，每隔3秒钟查看下用户操作结果。

**命令**：
```bash
python skills/paper/scripts/get_paper_detail.py <id_or_url> [--source arxiv|acm] [-o FILE]
```

**示例**：
```bash
# arXiv
python skills/paper/scripts/get_paper_detail.py https://arxiv.org/abs/2103.00020
python skills/paper/scripts/get_paper_detail.py 2103.00020 --source arxiv

# ACM：返回 abstract_url，直接使用浏览器打开查看（无登录限制，人机验证时用户配合）
python skills/paper/scripts/get_paper_detail.py https://dl.acm.org/doi/10.1145/3536221.3558052
python skills/paper/scripts/get_paper_detail.py 10.1145/3536221.3558052 --source acm
```

**返回**：arXiv 为 JSON 对象（`title`、`authors`、`summary`、`pdf_url`、`abstract_url` 等）。ACM 为对象，含 `abstract_url` 与 `message`（请直接使用浏览器打开查看详情，无登录限制，人机验证时用户配合）。

---

## 3. 下载论文 PDF

**不论 ACM 还是 arXiv，下载完成后请将文件重命名为「论文名字.pdf」。**（arXiv 脚本已自动按论文标题命名。）

- **arXiv**：使用 `scripts/download_pdf.py`，根据 ID 或链接下载 PDF，脚本会**自动重命名为论文标题.pdf**，返回保存路径等 JSON。
- **ACM**：脚本返回 **abstract_url**。请**直接使用浏览器**打开链接（无登录限制），在下载页面找到下载按钮，不要尝试使用其他工具下载，并**使用浏览器的下载功能**,点对应的保存按钮来保存 PDF；遇人机验证时用户会配合，总共最多等待 5 分钟，每隔3秒钟查看下用户操作结果；在浏览器下载的过程中不用并发操作;**下载完成后请将文件重命名为论文名字.pdf**。

**命令**：
```bash
python skills/paper/scripts/download_pdf.py <id_or_url> [--source arxiv|acm] [--output-dir DIR] [-o FILE]
```

**示例**：
```bash
# arXiv
python skills/paper/scripts/download_pdf.py https://arxiv.org/pdf/2103.00020.pdf --output-dir ./pdfs
python skills/paper/scripts/download_pdf.py 2103.00020 --source arxiv

# ACM：返回 abstract_url + 提示用浏览器打开，直接使用浏览器内下载功能保存 PDF
python skills/paper/scripts/download_pdf.py https://dl.acm.org/doi/10.1145/3536221.3558052
python skills/paper/scripts/download_pdf.py 10.1145/3536221.3558052 --source acm
```

**返回**：arXiv 为 JSON（`pdf_url`、`saved_path`、`success`、`error`，脚本已按论文标题命名）。ACM 为 JSON，含 `abstract_url` 与 `message`（请直接使用浏览器打开并下载，无登录限制，人机验证时用户配合；下载完成后重命名为论文名字.pdf）。

---

## 工作流速查

| 需求         | arXiv                         | ACM |
|--------------|-------------------------------|-----|
| 搜索论文     | `search_papers.py --source arxiv` | 同上脚本 `--source acm`，返回 **search_url**，直接使用浏览器搜索（无登录限制，人机验证用户配合） |
| 查看阅读详情 | `get_paper_detail.py`（链接或 `--source arxiv`） | 同上脚本（链接或 `--source acm`），返回 **abstract_url**，直接使用浏览器查看（无登录限制，人机验证用户配合） |
| 下载 PDF     | `download_pdf.py`（链接或 `--source arxiv`） | 同上脚本（链接或 `--source acm`），返回 **abstract_url** + 提示用浏览器下载；**下载完成后重命名为论文名字.pdf**（arXiv 脚本已自动命名） |

**根据链接判断渠道**：链接中含 `arxiv.org` → arXiv（走脚本）；含 `dl.acm.org` → ACM（返回链接与提示，**请直接使用浏览器操作，无登录限制，人机验证时用户配合**）。

## 依赖与环境

- Python 3.6+，仅使用标准库，无需安装第三方包。
- arXiv 请求请遵守其 API 使用条款；大批量请求建议加延时（如 3 秒）。
- ACM 由脚本生成链接；**请直接使用浏览器进行搜索/详情/下载**，无登录限制；遇人机验证时用户会配合，总共最多等待 5 分钟，每隔3秒钟查看下用户操作结果。

## 参考

- arXiv / ACM 参数与链接格式见 [reference.md](reference.md)。
