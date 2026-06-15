# 学术论文查询技能参考资料

## API 接口文档

### 搜索学术论文接口

#### 请求地址
```
GET https://turing-scholar-online.alibaba-inc.com/api/search
```

#### 请求参数
- `query` (String, 必需): 查询内容
- `sortBy` (String, 可选): 对结果进行排序的顺序关键词。可选项为（-created_time|+created_time|-citation_count）。也可以不填：代表"按照文本相关性、影响因子等指标计算分数综合排序"。
- `start` (Integer, 必需): 翻页起始数量（默认为0）
- `hit` (Integer, 必需): 召回数量（默认为10）

#### 响应体
```json
{
  "success": true,
  "status": 200,
  "totalCount": 100,
  "data": [
    {
      "paperId": "论文ID",
      "title": "论文标题",
      "authors": [
        {
          "name": "作者姓名"
        }
      ],
      "abs": "论文摘要",
      "citationCount": 10,
      "score": 0.95,
      "dataSet": "数据集名称",
      "openAccessUrl": "开放访问链接"
    }
  ]
}
```

---

### 获取论文详情接口

#### 请求地址
```
GET https://turing-scholar-online.alibaba-inc.com/api/get_doc_detail
```

#### 请求参数
- `doc_id` (String, 必需): 文档id

#### 响应体
```json
{
  "success": true,
  "status": 200,
  "data": {
    "title": "论文标题",
    "author": "作者信息",
    "paperId": "论文ID",
    "docType": "文档类型",
    "docAbstract": "文档摘要",
    "abs": "摘要",
    "tldr": "TL;DR摘要",
    "citationCount": 10,
    "status": "状态",
    "timestamp": "时间戳",
    "modifiedTimestamp": "修改时间戳",
    "url": "下载链接",
    "sourceUrl": "原始链接",
    "openAccessUrl": "开放访问链接"
  }
}
```
