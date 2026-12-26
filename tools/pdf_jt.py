#!/usr/bin/env python3
"""解题人 PDF 빌드: 대화문 md -> pandoc html -> Chromium PDF (부별 4권 + 전체)."""
import glob, os, subprocess, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, '解题人', '대화문'); OUT = os.path.join(ROOT, '解题人', 'PDF')
PARTS = {'1': '1부 破题 (민간기업 컨설팅) · 2021.7~2022.12', '2': '2부 掌舵 (제조기업 CEO·CFO) · 2023.3~2024.12',
         '3': '3부 照账 (독립 경영감사) · 2025.1~2025.12', '4': '4부 献策 (정책 자문 싱크탱크) · 2026.1~2026.11'}
CSS = """@page { size: A4; margin: 18mm 16mm; }
body { font-family: "WenQuanYi Zen Hei", "DejaVu Sans", sans-serif; font-size: 10.5pt; line-height: 1.65; color:#111; }
h1 { font-size: 20pt; page-break-before: always; border-bottom: 2px solid #333; padding-bottom: 4pt; }
h1.part { font-size: 28pt; text-align:center; margin-top: 40%; border:none; }
h2 { font-size: 14pt; margin-top: 18pt; page-break-after: avoid; } h3 { font-size: 12pt; color:#444; page-break-after: avoid; }
p { margin: 3pt 0; } table { border-collapse: collapse; width: 100%; font-size: 9pt; margin: 6pt 0; }
th, td { border: 1px solid #999; padding: 3pt 5pt; vertical-align: top; } th { background: #eee; } tr { page-break-inside: avoid; }
hr { border: none; border-top: 1px dashed #aaa; margin: 14pt 0; }
.cover { text-align:center; margin-top: 35%; } .cover h1 { page-break-before: avoid; border:none; font-size: 34pt; }"""
JS = r"""const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();
for(const [h,o] of JSON.parse(process.argv[2])){await p.goto('file://'+h,{waitUntil:'load'});
await p.pdf({path:o,format:'A4',printBackground:true,displayHeaderFooter:true,headerTemplate:'<span></span>',
footerTemplate:'<div style="font-size:8pt;width:100%;text-align:center;color:#666">解题人 · <span class="pageNumber"></span> / <span class="totalPages"></span></div>',
margin:{top:'18mm',bottom:'18mm',left:'16mm',right:'16mm'}});console.log('done',o);}await b.close();})();"""
def main():
    os.makedirs(OUT, exist_ok=True); tmp = tempfile.mkdtemp()
    open(f'{tmp}/s.css', 'w').write(CSS); open(f'{tmp}/p.js', 'w').write(JS)
    jobs = []
    for name, parts, title in [(f'解题人_{k}부', [k], v) for k, v in PARTS.items()] + [('解题人_전체', list(PARTS), '전 4부 56화')]:
        md = f'<div class="cover"><h1>解题人</h1><p style="font-size:16pt">{title}</p><p>표준 중국어 대화문 · 각 화 120턴 · 한글 해석 포함</p></div>\n\n'
        for k in parts:
            if len(parts) > 1: md += f'\n\n<h1 class="part">{PARTS[k]}</h1>\n\n'
            for f in sorted(glob.glob(f'{SRC}/{k}-*.md')): md += '\n\n' + open(f).read() + '\n\n'
        open(f'{tmp}/{name}.md', 'w').write(md)
        subprocess.run(['pandoc', f'{tmp}/{name}.md', '-f', 'markdown-yaml_metadata_block', '-t', 'html5', '-s',
                        '--metadata', f'pagetitle={name}', '-c', f'{tmp}/s.css', '--embed-resources', '-o', f'{tmp}/{name}.html'], check=True)
        jobs.append([f'{tmp}/{name}.html', f'{OUT}/{name}.pdf'])
    import json; subprocess.run(['node', f'{tmp}/p.js', json.dumps(jobs)], check=True, cwd=tmp)
if __name__ == '__main__': main()
