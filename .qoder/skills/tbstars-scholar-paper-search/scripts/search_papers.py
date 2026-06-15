#!/usr/bin/env python3
"""
学术论文搜索脚本
用于搜索学术论文，基于Turing Scholar项目新API接口
"""

try:
    import urllib.request
    import urllib.parse
    import json
    import argparse
    from typing import Dict, List, Optional
    from urllib.error import URLError, HTTPError
except ImportError as e:
    print(f"错误: 导入库失败 - {e}")
    exit(1)

# 全局默认主机
DEFAULT_HOST = "turing-scholar-online.alibaba-inc.com"


def search_papers(query: str, 
                 sort_by: Optional[str] = None,
                 start: int = 0,
                 hit: int = 10) -> Dict:
    """
    搜索学术论文
    
    Args:
        query: 搜索关键词
        sort_by: 排序方式（可选），如"-created_time", "+created_time", "-citation_count"
        start: 翻页起始数量（默认为0）
        hit: 召回数量（默认为10）
    
    Returns:
        包含搜索结果的字典
    """
    # 使用默认主机
    host = DEFAULT_HOST
    # 确保host包含协议
    if not host.startswith(('http://', 'https://')):
        host = f"https://{host}"
    
    # 构建查询参数
    params = {'query': query, 'start': start, 'hit': hit}
    if sort_by:
        params['sortBy'] = sort_by
        
    query_string = urllib.parse.urlencode(params)
    url = f"{host}/api/search?{query_string}"
    
    headers = {}
    
    try:
        # 创建请求对象 - 使用GET方法
        req = urllib.request.Request(url, headers=headers, method='GET')
        
        # 发送请求
        with urllib.request.urlopen(req) as response:
            response_data = response.read().decode('utf-8')
            return json.loads(response_data)
    except HTTPError as e:
        print(f"HTTP错误: {e.code} - {e.reason}")
        try:
            error_response = e.read().decode('utf-8')
            return {"error": f"HTTP {e.code}: {error_response}"}
        except:
            return {"error": f"HTTP {e.code}: {e.reason}"}
    except URLError as e:
        print(f"URL错误: {e.reason}")
        return {"error": f"URL错误: {e.reason}"}
    except json.JSONDecodeError:
        print("响应不是有效的JSON格式")
        return {"error": "响应不是有效的JSON格式"}
    except Exception as e:
        print(f"请求错误: {e}")
        return {"error": str(e)}


def format_search_results(results: Dict) -> str:
    """
    格式化搜索结果
    
    Args:
        results: 搜索结果字典
    
    Returns:
        格式化后的结果字符串
    """
    if "error" in results:
        return f"搜索出错: {results['error']}"
    
    if not results.get("success"):
        return f"搜索失败: {results.get('errorMsg', '未知错误')}"
    
    data = results.get("data", [])
    total_count = results.get("totalCount", 0)
    
    if not data:
        return "未找到相关论文"
    
    formatted_result = f"找到 {total_count} 篇相关论文，显示前 {len(data)} 篇:\n\n"
    
    for i, paper in enumerate(data, 1):
        title = paper.get("title", "无标题")
        paper_id = paper.get("paperId", "未知ID")
        # 新接口中作者信息格式可能不同
        authors_data = paper.get("authors", [])
        if isinstance(authors_data, list):
            # 如果authors是对象数组
            authors = ", ".join([author.get("name", "") for author in authors_data if author.get("name")])
        elif isinstance(authors_data, str):
            # 如果authors是字符串
            authors = authors_data
        else:
            authors = "未知作者"
            
        abstract = paper.get("abs", "无摘要")[:200] + "..." if len(paper.get("abs", "")) > 200 else paper.get("abs", "无摘要")
        citation_count = paper.get("citationCount", 0)
        score = paper.get("score", 0)
        dataset = paper.get("dataSet", "未知数据集")
        open_access_url = paper.get("openAccessUrl", "无开放访问链接")
        
        formatted_result += f"{i}. 标题: {title}\n"
        formatted_result += f"   作者: {authors}\n"
        formatted_result += f"   论文ID: {paper_id}\n"
        formatted_result += f"   引用次数: {citation_count}\n"
        formatted_result += f"   相关性评分: {score:.2f}\n"
        formatted_result += f"   数据集: {dataset}\n"
        formatted_result += f"   开放访问链接: {open_access_url}\n"
        formatted_result += f"   摘要: {abstract}\n"
        formatted_result += "\n"
    
    return formatted_result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="学术论文搜索工具")
    parser.add_argument("--query", type=str, required=True, help="搜索关键词")
    parser.add_argument("--sort-by", type=str, default=None, help="排序方式（如：-created_time, +created_time, -citation_count）")
    parser.add_argument("--start", type=int, default=0, help="翻页起始数量（默认为0）")
    parser.add_argument("--hit", type=int, default=10, help="召回数量（默认为10）")
    
    args = parser.parse_args()
    
    results = search_papers(
        query=args.query,
        sort_by=args.sort_by,
        start=args.start,
        hit=args.hit
    )
    
    print(format_search_results(results))