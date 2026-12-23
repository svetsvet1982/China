#!/usr/bin/env python3
"""시즌 폴더에서 README(목차), A-Z 색인, PDF를 만든다.  usage: build_spy.py <season_dir> <work_dir>"""
import glob, os, re, sys, subprocess
import markdown
from pypinyin import lazy_pinyin

season, work = sys.argv[1], sys.argv[2]
files = sorted(glob.glob(f'{season}/第*.md'))
titles, index = [], {}
num, name = re.match(r'S(\d+)_(.+)', os.path.basename(os.path.normpath(season))).groups()
ko = {'双层账本': '이중 장부', '培训': '교육', '一带一路': '일대일로', '棋手们': '기사들', '舆论场': '여론장', '肥厚合同': '두꺼운 계약', '南方花园': '남쪽 정원', '黑色账册': '검은 장부', '玻璃屋': '유리 집', '红线': '붉은 선', '圆梅': '위안메이'}[name]
for n, f in enumerate(files, 1):
    t = open(f, encoding='utf-8').read()
    titles.append((t.split('\n')[0].lstrip('# ').strip(), os.path.basename(f)))
    part = t.split('## 핵심 표현')[1].split('\n## ')[0]
    for row in [l for l in part.split('\n') if l.startswith('|')][2:]:
        c = [x.strip() for x in row.strip('|').split('|')]
        word = c[0].strip('*')
        index.setdefault(word, [c[1], c[2], []])[2].append(n)

key = lambda w: (''.join(lazy_pinyin(w)).lower(), w)
out, letter = [f'# 시즌 {num} 핵심 표현 A–Z 색인', ''], None
for w in sorted(index, key=key):
    first = re.sub('[^a-z]', '', key(w)[0])[:1].upper() or '#'
    if first != letter:
        letter = first
        out += ['', f'## {letter}', '', '| 표현 | 병음 | 뜻 | 화 |', '|---|---|---|---|']
    py, mean, eps = index[w]
    out.append(f'| {w} | {py} | {mean} | {", ".join(map(str, sorted(set(eps))))} |')
open(f'{season}/색인_A-Z.md', 'w', encoding='utf-8').write('\n'.join(out) + '\n')

toc = [f'# 시즌 {num} 《{name}》 ({ko})', '',
       '정치·첩보 스릴러 낭독 학습 시리즈 · 15화 · 난이도 A2~B1 · 대사마다 한국어 번역', '',
       '모든 인물·기관·사건은 허구입니다.', '', '## 낭독 순서',
       '1. 장면 하나를 번역을 보며 뜻을 확인한다.',
       '2. 중국어만 보고 소리 내어 두 번 읽는다.',
       '3. 한국어만 보고 중국어로 말해 본다.',
       '4. 화 끝의 따라 말하기와 역할 바꿔 말하기를 한다.', '', '## 목차']
toc += [f'- [{t}]({f})' for t, f in titles]
toc += ['', '- [핵심 표현 A–Z 색인](색인_A-Z.md)', '- [설정집 (뒤 내용 누설 주의)](_설정집.md)', f'- [PDF]({name}_S{num}.pdf)']
open(f'{season}/README.md', 'w', encoding='utf-8').write('\n'.join(toc) + '\n')

CSS = """@page{size:A4}
body{font-family:'Noto Serif CJK SC','WenQuanYi Zen Hei',serif;font-size:11pt;line-height:1.6;color:#1d1d1d}
h1{font-size:18pt;color:#1f3a5f;border-bottom:2px solid #1f3a5f}h2{font-size:13pt;color:#1f3a5f}
h3{font-size:11pt;background:#e9eef4;padding:3px 8px;border-left:4px solid #1f3a5f;break-after:avoid}
.ep{break-before:page}p{margin:6px 0;break-inside:avoid}
blockquote{margin:0;color:#666;font-size:9.5pt}blockquote p{margin:0}
table{border-collapse:collapse;width:100%;font-size:9pt}th,td{border:1px solid #bbb;padding:3px 5px;vertical-align:top}
tr{break-inside:avoid}"""
def sec(path):
    t = open(path, encoding='utf-8').read()
    # 대사와 번역이 붙어 보이게: 대사 줄 다음에 빈 줄을 넣는다
    t = re.sub(r'(?m)^(\*\*[^*\n]+\*\*：.*)\n(> )', r'\1\n\n\2', t)
    return '<section class="ep">' + markdown.markdown(t, extensions=['tables']) + '</section>'
html = ('<!doctype html><meta charset="utf-8"><style>' + CSS + '</style>'
        + ''.join(sec(f) for f in [f'{season}/README.md'] + files + [f'{season}/색인_A-Z.md']))
open(f'{work}/season.html', 'w', encoding='utf-8').write(html)
js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://'+process.argv[1],{waitUntil:'load',timeout:120000});
await p.pdf({path:process.argv[2],format:'A4',printBackground:true,displayHeaderFooter:true,headerTemplate:'<div></div>',
footerTemplate:'<div style="font-size:8px;width:100%;text-align:center;color:#888"><span class="pageNumber"></span> / <span class="totalPages"></span></div>',
margin:{top:'16mm',bottom:'18mm',left:'15mm',right:'15mm'}});await b.close();})();"""
subprocess.run(['node', '-e', js, os.path.abspath(f'{work}/season.html'), os.path.abspath(f'{season}/{name}_S{num}.pdf')], check=True)
print('episodes', len(files), 'expressions', len(index))
