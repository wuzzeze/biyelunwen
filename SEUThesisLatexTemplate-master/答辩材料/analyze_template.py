"""分析东南大学.pptx模板的文本框结构，辅助版式映射"""
import json
import sys

data = json.load(open('答辩材料/template-inventory.json'))

print("=== JSON顶层结构 ===")
print("类型:", type(data).__name__)
if isinstance(data, dict):
    print("keys示例:", list(data.keys())[:5])
    first_key = list(data.keys())[0]
    print(f"\n样例 '{first_key}':")
    print(json.dumps(data[first_key], ensure_ascii=False, indent=1)[:1000])
elif isinstance(data, list):
    print("长度:", len(data))
    print(json.dumps(data[0], ensure_ascii=False, indent=1)[:1000])
