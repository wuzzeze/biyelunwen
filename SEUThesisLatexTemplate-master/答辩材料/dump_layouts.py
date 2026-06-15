"""导出模板每页的版式指纹，用于内容映射规划。输出到 layouts_dump.txt"""
import json

data = json.load(open('答辩材料/template-inventory.json'))

lines = []
for idx in range(89):
    key = f'slide-{idx}'
    if key not in data:
        continue
    shapes = data[key]
    n = len(shapes)
    lines.append(f"\n{'='*70}")
    lines.append(f"[slide-{idx}] 共 {n} 个文本框")
    for sk, sv in shapes.items():
        ptype = sv.get('placeholder_type', '-')
        l = sv.get('left', 0)
        t = sv.get('top', 0)
        w = sv.get('width', 0)
        h = sv.get('height', 0)
        # 取首段文本
        paras = sv.get('paragraphs', [])
        txt = ' / '.join(p.get('text', '') for p in paras if p.get('text'))
        txt = txt.replace('\n', ' ')[:50]
        lines.append(f"  {sk} [{ptype}] pos=({l:.1f},{t:.1f}) size=({w:.1f}x{h:.1f}) | {txt}")

open('答辩材料/layouts_dump.txt', 'w').write('\n'.join(lines))
print(f"已导出 {len([l for l in lines if l.startswith('[slide')])} 页版式到 layouts_dump.txt")
print(f"总行数: {len(lines)}")
