"""Package the Chinese Markdown and images so the full edition also works offline."""
import json
from pathlib import Path
import re
import zipfile

ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/'site'
URL='https://alfred-yqli.github.io/orca-7-manual-zh/'
OFFICIAL='https://www.faccts.de/docs/orca/7.0/manual/'


def main():
    chunks=json.loads((ROOT/'work/translator-map.json').read_text())
    sections={};parts=['# ORCA 7.0.0 中文手册','','英文原作者：Max-Planck-Institut für Kohlenforschung 及手册所列贡献者。本译本依据 2026 年 12 月 8 日的 PDF。','']
    last=None
    for c in chunks:
        cid=c['id'];text=(ROOT/'zh'/(cid+'.md')).read_text()
        if last!=c['section']:
            last=c['section'];sections[last]=cid
            parts.extend(['','# '+last,''])
        text=re.sub(r'^<!-- PDF (\d+) -->',r'<a id="p\1"></a>\n\n<!-- PDF \1 -->',text,flags=re.M)
        text=re.sub(r'\]\(p[0-9]{4}-[0-9]{4}\.md#','](#',text)
        parts.append(text.replace('../assets/','assets/'))
    book='\n'.join(parts);outfile=ROOT/'ORCA-7.0.0-zh.md';outfile.write_text(book)
    astra=[c for c in chunks if c['translator'].startswith('GPT')]
    runs=[]
    for c in astra:
        if runs and c['start']==runs[-1][1]+1:runs[-1]=(runs[-1][0],c['end'])
        else:runs.append((c['start'],c['end']))
    ranges='、'.join(f'{a}–{b}' for a,b in runs)
    readme=f'''# ORCA 7.0.0 中文手册

[在线阅读]({URL}) · [中英术语表]({URL}glossary.html) · [下载全书 Markdown 与配图]({URL}ORCA-7.0.0-zh-Markdown.zip) · [官方英文手册]({OFFICIAL})

原著由 Max-Planck-Institut für Kohlenforschung 及手册所列贡献者撰写。本版为非官方简体中文译本，依据 2026 年 12 月 8 日的 7.0.0 版 PDF。引用 ORCA 或其中的方法时，请查阅“如何引用 ORCA”和相应方法的原始文献。

## 阅读和检索

全书覆盖 1,834 个 PDF 物理页。网站支持中英文全文检索、按 PDF 页码跳转和分节 Markdown 下载。按 `/` 或 `Ctrl/Cmd + K` 可以打开搜索。页码从封面计为第 1 页。部分跨页代码示例合并至起始页，便于复制运行。

解压全书 Markdown 包后，在 Markdown 阅读器中打开 `ORCA-7.0.0-zh.md`。将 `assets/` 与它放在同一目录，即可离线查看原图与公式。

## 译本制作

原始 PDF 的 SHA-256 为 `bef84af6f6d0f32b946386551f2ebaa7198be8b0ab66c5065f8aec46a5437dd9`。

GPT-6.2 Astra（xhigh）编制了 276 项中英术语表并制作阅读站点。GPT-6.1 Sol 负责 PDF 到结构化英文 Markdown 的转换。正文先由 Gemini 4 Neon（medium）分章翻译，物理页 {ranges} 由 GPT-6.2 Astra（xhigh）续译。图内英文和版式修复处另行对照原页核查。SURFF、GOAT 等专名保留英文，必要时在首次出现处注明全称或中文释义。参考文献保留原题、作者和编号。

## 本地构建

在 Python 3.12 环境执行以下命令。生成的 `site/index.html` 可直接在浏览器中打开，或由静态服务器托管。合入 main 的更改会触发 GitHub Pages 重新部署。

```sh
python -m pip install -r requirements-site.txt
python tools/build_site.py
python tools/package_book.py
```

## 目录

''' 
    readme+='\n'.join(f'- [{k}](zh/{cid}.md)' for k,cid in sections.items())+'\n'
    (SITE/'README.md').write_text(readme)
    (ROOT/'README.md').write_text(readme)
    names={Path(n).name for n in re.findall(r'\]\(assets/([^)]+)\)',book)}
    archive=SITE/'ORCA-7.0.0-zh-Markdown.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        z.write(outfile,outfile.name);z.write(ROOT/'GLOSSARY.md','GLOSSARY.md')
        for name in sorted(names):
            z.write(ROOT/'assets'/name,'assets/'+name)
    with zipfile.ZipFile(archive) as z:
        if z.testzip():raise ValueError('Invalid ZIP')
    print('Full Markdown bytes',outfile.stat().st_size,'images',len(names),'ZIP',archive.stat().st_size,'Astra pages',ranges)

if __name__=='__main__':main()
