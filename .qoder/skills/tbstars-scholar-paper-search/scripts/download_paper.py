#!/usr/bin/env python3
"""
学术论文下载脚本
用于下载学术论文，基于Turing Scholar项目API接口返回的URL
"""

try:
    import urllib.request
    import os
    import argparse
    import re
    from typing import Optional
    from urllib.error import URLError, HTTPError
except ImportError as e:
    print(f"错误: 导入库失败 - {e}")
    exit(1)


def sanitize_filename(title: str) -> str:
    """
    清理文件名，移除不安全字符
    
    Args:
        title: 原始标题
    
    Returns:
        清理后的文件名
    """
    # 替换不安全的文件名字符
    sanitized = re.sub(r'[<>:"/\\|?*]', '_', title)
    # 移除控制字符
    sanitized = ''.join(c for c in sanitized if ord(c) >= 32)
    # 限制长度
    if len(sanitized) > 100:
        sanitized = sanitized[:100]
    return sanitized.strip()


def download_paper(url: str, title: Optional[str] = None, filename: Optional[str] = None, output_dir: str = None) -> bool:
    """
    下载学术论文
    
    Args:
        url: 论文下载链接
        title: 论文标题（可选，如果提供且未指定filename，则使用title作为文件名）
        filename: 保存的文件名（可选，如果未提供则尝试从URL或标题中提取）
        output_dir: 保存文件的目录（默认为用户Downloads目录）
    
    Returns:
        成功返回True，失败返回False
    """
    # 如果未指定输出目录，则使用用户Downloads目录
    if output_dir is None:
        home_dir = os.path.expanduser("~")
        output_dir = os.path.join(home_dir, "Downloads")
    
    # 创建输出目录（如果不存在）
    os.makedirs(output_dir, exist_ok=True)
    
    # 如果未指定文件名，优先使用标题，否则尝试从URL中提取
    if not filename:
        if title:
            # 使用提供的标题作为文件名
            sanitized_title = sanitize_filename(title)
            # 确保文件扩展名为PDF
            if not sanitized_title.lower().endswith('.pdf'):
                sanitized_title += '.pdf'
            filename = sanitized_title
        else:
            # 从URL中提取文件名
            basename = os.path.basename(url.split('?')[0])  # 移除查询参数
            if basename and '.' in basename:
                filename = basename
            else:
                # 如果无法从URL中提取，则使用默认名称
                filename = "paper.pdf"
    
    filepath = os.path.join(output_dir, filename)
    
    try:
        print(f"开始下载论文: {url}")
        print(f"保存路径: {filepath}")
        
        # 发送请求下载文件
        urllib.request.urlretrieve(url, filepath)
        
        print(f"论文下载成功: {filepath}")
        return True
        
    except HTTPError as e:
        print(f"HTTP错误: {e.code} - {e.reason}")
        return False
    except URLError as e:
        print(f"URL错误: {e.reason}")
        return False
    except Exception as e:
        print(f"下载错误: {e}")
        return False


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="学术论文下载工具")
    parser.add_argument("--url", type=str, required=True, help="论文下载链接")
    parser.add_argument("--title", type=str, default=None, help="论文标题（用于生成文件名）")
    parser.add_argument("--filename", type=str, default=None, help="保存的文件名（可选，如果提供则优先使用）")
    parser.add_argument("--output-dir", type=str, default=None, help="保存文件的目录（默认为用户Downloads目录）")
    
    args = parser.parse_args()
    
    success = download_paper(
        url=args.url,
        title=args.title,
        filename=args.filename,
        output_dir=args.output_dir
    )
    
    if success:
        print("下载完成！")
    else:
        print("下载失败！")
        exit(1)