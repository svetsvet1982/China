#!/usr/bin/env python3
"""시즌 화 파일 규격 검사: 턴 수, 장면 수, 번역 누락, 핵심 표현 수."""
import glob, re, sys
bad = 0
for f in sys.argv[1:]:
    L = open(f, encoding='utf-8').read().split('\n')
    turns = [i for i, l in enumerate(L) if re.match(r'\*\*[^*]+\*\*：', l)]
    missing = [i + 1 for i in turns if i + 1 >= len(L) or not L[i + 1].startswith('> ')]
    scenes = sum(l.startswith('### 장면') for l in L)
    sec = '\n'.join(L).split('## 핵심 표현')
    rows = 0
    if len(sec) > 1:
        rows = sum(l.startswith('|') for l in sec[1].split('\n## ')[0].split('\n')) - 2
    ok = 130 <= len(turns) <= 150 and 8 <= scenes <= 12 and not missing and rows >= 12
    bad += not ok
    print('OK ' if ok else 'NG ', f.split('/')[-1], f'turns={len(turns)} scenes={scenes} expr={rows} missing={missing[:5]}')
sys.exit(1 if bad else 0)
