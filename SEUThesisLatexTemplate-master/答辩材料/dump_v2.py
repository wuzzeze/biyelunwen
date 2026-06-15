# -*- coding: utf-8 -*-
"""递归dump working_v2.pptx每页shape结构(含GROUP嵌套)，输出shape路径供填充脚本定位。"""
import sys
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

prs = Presentation('working_v2.pptx')


def walk(shapes, prefix=''):
    out = []
    for i, sh in enumerate(shapes):
        path = f'{prefix}{i}'
        if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
            out.append((path, 'GROUP', sh, ''))
            out.extend(walk(sh.shapes, prefix=path + '>'))
        else:
            t = ''
            sz = ''
            if sh.has_text_frame:
                t = sh.text_frame.text.strip().replace('\n', '/')
                for p in sh.text_frame.paragraphs:
                    for r in p.runs:
                        if r.font.size:
                            sz = str(int(r.font.size.pt)) + 'pt'
                            break
                    if sz:
                        break
            typ = str(sh.shape_type).split()[0] if sh.shape_type else 'NONE'
            out.append((path, typ, sh, f'{sz}|{t}'))
    return out


pages = sys.argv[1:] if len(sys.argv) > 1 else range(24)
for idx in pages:
    idx = int(idx)
    s = prs.slides[idx]
    print(f'===== 页{idx} =====')
    for path, typ, sh, info in walk(s.shapes):
        L = sh.left / 914400 if sh.left is not None else 0
        T = sh.top / 914400 if sh.top is not None else 0
        W = sh.width / 914400 if sh.width is not None else 0
        H = sh.height / 914400 if sh.height is not None else 0
        mark = ''
        if typ == 'PICTURE':
            mark = '[PIC]'
        print(f'  {path:10s} {typ:10s}{mark} L%.2f T%.2f W%.2f H%.2f | {info}' % (L, T, W, H))
