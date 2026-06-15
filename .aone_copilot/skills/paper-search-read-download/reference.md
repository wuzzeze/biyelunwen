# 论文技能参考（paperv2）：arXiv + ACM

## 渠道识别（根据链接即知用哪个渠道）

| 链接特征 | 渠道 |
|----------|------|
| `arxiv.org/abs/`、`arxiv.org/pdf/`、`export.arxiv.org/` | arXiv |
| `dl.acm.org/doi/`、`dl.acm.org/action/doSearch` | ACM |
| ID 格式 `10.1145/xxx` 或 `10.5555/xxx` | ACM（DOI） |
| ID 格式纯数字如 `2103.00020` 或 `cs/0704.0001` | arXiv |

---

## arXiv

### API 端点

- **Query API**: `https://export.arxiv.org/api/query`
- 返回格式: Atom XML（脚本内解析为 JSON 输出）

### 搜索参数（search_papers.py --source arxiv）

| 参数 | 类型 | 默认 | 说明 |
|------|------|------|------|
| search_query | string | 必填 | 查询表达式 |
| start | int | 0 | 分页偏移 |
| max_results | int | 10 | 单次条数，建议 ≤100，单次最多 2000 |
| sortBy | string | relevance | relevance / lastUpdatedDate / submittedDate |
| sortOrder | string | descending | ascending / descending |

### 查询语法（search_query）

- `all:关键词`：标题+摘要+全文
- `ti:关键词`：标题
- `au:作者名`：作者
- `cat:分类`：如 `cs.LG`、`cs.AI`
- 组合：`ti:attention AND cat:cs.LG`、`all:transformer OR all:bert`

### 单篇详情与 PDF

- 详情：API `id_list` 参数，值为 arXiv ID（如 `2103.00020`）。
- PDF 链接：`https://arxiv.org/pdf/{arXiv_ID}.pdf`

### 使用条款

- 请求请设置合理 User-Agent；大批量请求建议每次间隔 ≥3 秒。
- 官方说明: https://info.arxiv.org/help/api/user-manual.html

---

## ACM Digital Library (https://dl.acm.org/)

### 说明

- **ACM 无可用脚本接口**（无公开免费 API，且站点常有人机验证、登录等限制）。
- 当用户需要 ACM 时：**提示用户使用外部浏览器访问**（如系统默认浏览器），**不要使用工具浏览器**，否则可能无法打开；若出现人机验证（CAPTCHA），由用户在外置浏览器中自行完成验证。
- 脚本在 `--source acm` 或检测到 ACM 链接时，仅返回供浏览器打开的 URL（`search_url` / `abstract_url`）及提示文案，不请求 ACM 站点。

### 搜索 URL（供浏览器打开）

- 格式：`https://dl.acm.org/action/doSearch?AllField={query}&expand=all&startPage={page}&pageSize={size}&sortBy={sort}`
- 参数：
  - `AllField`：查询词
  - `pageSize`：每页条数，**10 / 20 / 50**
  - `startPage`：页码，0 起
  - `sortBy`：**Relevance**、**Earliest**、**Latest**、**Downloaded**、**Cited**

### 论文页与 DOI

- 论文页：`https://dl.acm.org/doi/{DOI}`，例如 `https://dl.acm.org/doi/10.1145/3536221.3558052`
- DOI 前缀多为 `10.1145`；部分跨库文献为 `10.5555`。

### PDF 下载

- 用户需在浏览器中打开摘要页（详情页），登录或完成人机验证后，**对 PDF 链接右键 →「链接另存为」保存，不要直接点击打开**。
