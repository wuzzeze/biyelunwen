#!/usr/bin/env python3
"""
学术论文详情获取脚本
用于获取特定学术论文的详细信息，基于Turing Scholar项目新API接口
"""

try:
    import urllib.request
    import urllib.parse
    import json
    import argparse
    from typing import Dict, Optional
    from urllib.error import URLError, HTTPError
except ImportError as e:
    print(f"错误: 导入库失败 - {e}")
    exit(1)

# 全局默认主机
DEFAULT_HOST = "turing-scholar-online.alibaba-inc.com"


def get_paper_details(doc_id: str) -> Dict:
    """
    获取论文详细信息
    
    Args:
        doc_id: 文档ID
    
    Returns:
        包含论文详情的字典
    """
    # 使用默认主机
    host = DEFAULT_HOST
    # 确保host包含协议
    if not host.startswith(('http://', 'https://')):
        host = f"https://{host}"
    
    # 使用查询参数而不是路径参数
    params = {'doc_id': doc_id}
    query_string = urllib.parse.urlencode(params)
    url = f"{host}/api/get_doc_detail?{query_string}"
    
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


def format_paper_details(details: Dict) -> str:
    """
    格式化论文详情
    
    Args:
        details: 论文详情字典
    
    Returns:
        格式化后的详情字符串
    """
    if "error" in details:
        return f"获取详情出错: {details['error']}"
    
    if not details.get("success"):
        return f"获取详情失败: {details.get('errorMsg', '未知错误')}"
    
    data = details.get("data", {})
    
    if not data:
        return "未找到论文详情"
    
    # 提取论文信息，适应新API的字段结构
    title = data.get("title", "无标题")
    authors = data.get("author", "未知作者")
    paper_id = data.get("paperId", "未知论文ID")
    doc_type = data.get("docType", "未知类型")
    doc_abstract = data.get("docAbstract", data.get("abs", "无摘要"))
    abs_field = data.get("abs", "无摘要")
    tldr = data.get("tldr", "无简要摘要")
    citation_count = data.get("citationCount", 0)
    status = data.get("status", "未知状态")
    timestamp = data.get("timestamp", "未知时间")
    modified_timestamp = data.get("modifiedTimestamp", "未知修改时间")
    
    # 获取链接信息
    download_url = data.get("url", "无下载链接")
    source_url = data.get("sourceUrl", "无原始链接")
    open_access_url = data.get("openAccessUrl", "无开放访问链接")
    
    formatted_result = f"论文详情:\n"
    formatted_result += f"标题: {title}\n"
    formatted_result += f"作者: {authors}\n"
    formatted_result += f"论文ID: {paper_id}\n"
    formatted_result += f"文档类型: {doc_type}\n"
    formatted_result += f"引用次数: {citation_count}\n"
    formatted_result += f"状态: {status}\n"
    formatted_result += f"时间戳: {timestamp}\n"
    formatted_result += f"修改时间戳: {modified_timestamp}\n\n"
    
    formatted_result += f"摘要: {abs_field}\n\n"
    formatted_result += f"文档摘要: {doc_abstract}\n\n"
    formatted_result += f"简要摘要(TL;DR): {tldr}\n\n"
    
    formatted_result += f"下载链接: {download_url}\n"
    formatted_result += f"原始链接: {source_url}\n"
    formatted_result += f"开放访问链接: {open_access_url}\n"
    
    return formatted_result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="学术论文详情获取工具")
    parser.add_argument("--doc-id", type=str, required=True, help="文档ID")
    
    args = parser.parse_args()
    
    details = get_paper_details(
        doc_id=args.doc_id
    )
    
    print(format_paper_details(details))
