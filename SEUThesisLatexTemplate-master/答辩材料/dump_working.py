"""导出 working.pptx 每页待填文本框清单到 working_dump.txt"""
import json

data = json.load(open('答辩材料/text-inventory.json'))

lines = []
for idx in range(24):
    key = f'slide-{idx}'
    if key not in data:
        continue
    shapes = data[key]
    lines.append(f"\n{'='*60}")
    lines.append(f"[最终页 {idx+1}] {key} — {len(shapes)} 框")
    for sk, sv in shapes.items():
        l = sv.get('left', 0); t = sv.get('top', 0)
        w = sv.get('width', 0); h = sv.get('height', 0)
        paras = sv.get('paragraphs', [])
        txt = ' | '.join(p.get('text', '') for p in paras if p.get('text'))
        txt = txt.replace('\n', ' ')[:55]
        lines.append(f"  {sk} ({l:.1f},{t:.1f} {w:.1f}x{h:.1f}) :: {txt}")

open('答辩材料/working_dump.txt', 'w').write('\n'.join(lines))
print(f"导出完成，{len(lines)} 行")
