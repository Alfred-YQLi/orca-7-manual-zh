"""Build a static Chinese reader from zh/ and the chronological PDF map."""
import argparse
from collections import defaultdict
from html import escape
import json
from pathlib import Path
import re
import shutil
from urllib.parse import urlsplit

import markdown
from lxml import html

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'site'
STAMPS=re.compile(r'^<!-- PDF (\d+) -->[ \t]*$',re.M)
HEADING=re.compile(r'^#{1,6}\s+((?:[0-9]+|[A-C])(?:\.\d+)+)\.?\s+(.+?)\s*$',re.M)
ALLOW={'p','br','hr','ul','ol','li','table','thead','tbody','tr','th','td','em','strong','b','i','sup','sub','code','pre','blockquote','h1','h2','h3','h4','h5','h6','a','img','div','span','del'}
SECTIONS=['封面与目录','前言','ORCA 7.0 新特性','如何引用 ORCA','手册使用说明','快速入门','基础设置','模型化学方法','结构与反应性','光谱与性质','多尺度模拟','分子动力学','工作流与自动化','实用程序与可视化','ORCA 程序架构','详细更新记录','ORCA 相关出版物','缩略语表','参考文献']
HOME_EXAMPLE='! HF def2-SVP\n\n* xyz 0 1\nO   0.0000   0.0000   0.0626\nH  -0.7920   0.0000  -0.4973\nH   0.7920   0.0000  -0.4973\n*'


def safe_url(url):
    return not url.startswith('//') and urlsplit(url).scheme.lower() in ('','http','https','mailto')


def render(md):
    raw=markdown.markdown(md,extensions=['tables','fenced_code','sane_lists'])
    tree=html.fragment_fromstring(raw,create_parent='div')
    for el in list(tree.iterdescendants()):
        if not isinstance(el.tag,str) or el.tag in {'script','style','iframe','form','object'}:
            if hasattr(el,'drop_tree'):el.drop_tree()
            continue
        if el.tag not in ALLOW:
            el.drop_tag()
            continue
        for key,val in list(el.attrib.items()):
            allowed=(el.tag=='a' and ((key=='href' and safe_url(val)) or (key=='id' and re.fullmatch(r'md-[a-z-]+',val)))) or (el.tag=='img' and (key=='alt' or key=='src' and val.startswith('../assets/') and '..' not in val[10:]))
            if not allowed:del el.attrib[key]
        if el.tag=='img':
            el.set('loading','lazy')
        if el.tag=='table':
            wrap=html.Element('div',{'class':'scroll-table'})
            el.addprevious(wrap);wrap.append(el)
    txt=' '.join(' '.join(tree.itertext()).split())
    return ''.join(html.tostring(c,encoding='unicode',method='html') for c in tree),txt


def reference_links(markup,cid,targets,refs,used,page):
    tree=html.fragment_fromstring(markup,create_parent='div')
    for el in tree.xpath('./h1|./h2|./h3|./h4|./h5|./h6'):
        m=re.match(r'((?:[A-C]|[0-9]+)(?:\.\d+)+)(?:\.|\s|$)',el.text_content().strip())
        if m:
            key='sec-'+m[1].replace('.','-')
            if key not in used:el.set('id',key);used.add(key)
    if page>=1791:
        for el in tree.xpath('./p'):
            m=re.match(r'\[(\d+)\]\s',el.text_content())
            if m:el.set('id','bib-'+m[1])
    for a in tree.xpath('.//a[@href]'):
        url=a.get('href')
        if re.fullmatch(r'p[0-9]{4}-[0-9]{4}\.md#md-[a-z-]+',url):a.set('href',url.replace('.md#','.html#'))
    for el in tree.xpath('.//img[@src]'):
        if el.getparent().tag=='a':continue
        anchor=html.Element('a',href=el.get('src'));el.addprevious(anchor);anchor.append(el)
    pattern=re.compile(r'(?:第\s*|[Ss]ection\s+)((?:[A-C]|\d+)(?:\.\d+)+)(?:\s*节)?|\[(\d+)\]')
    if page<1791:
        for slot in tree.xpath('.//text()[not(ancestor::a or ancestor::pre or ancestor::code or ancestor::h1 or ancestor::h2 or ancestor::h3 or ancestor::h4 or ancestor::h5 or ancestor::h6)]'):
            matches=[(m,(targets if m[1] else refs).get(m[1] or m[2])) for m in pattern.finditer(str(slot))]
            matches=[(m,url) for m,url in matches if url]
            if not matches:continue
            el=slot.getparent(); parent=el.getparent() if slot.is_tail else el
            if parent is None:continue
            pos=parent.index(el)+1 if slot.is_tail else 0
            if slot.is_tail:el.tail=str(slot)[:matches[0][0].start()]
            else:el.text=str(slot)[:matches[0][0].start()]
            for j,(m,url) in enumerate(matches):
                a=html.Element('a',href=url);a.text=m[0]
                end=matches[j+1][0].start() if j+1<len(matches) else len(str(slot))
                a.tail=str(slot)[m.end():end];parent.insert(pos,a);pos+=1
    return ''.join(html.tostring(e,encoding='unicode',method='html') for e in tree)


def layout(title,content,root):
    q=escape(title)
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{q} · ORCA 7.0.0 中文手册</title><link rel="stylesheet" href="{root}style.css"><script defer src="{root}reader.js"></script></head><body data-root="{root}"><a class="skip" href="#main">跳至正文</a><header><a class="brand" href="{root}index.html">ORCA <span>7.0.0 中文手册</span></a><nav aria-label="主导航"><a href="{root}index.html#directory">目录</a><a href="{root}glossary.html">术语表</a><button data-search type="button">搜索</button></nav></header>{content}<footer class="foot">ORCA 7.0.0 非官方中文译本。英文原作者为 Max-Planck-Institut für Kohlenforschung 及手册所列贡献者。 <a href="https://www.faccts.de/docs/orca/7.0/manual/">官方英文手册</a></footer><dialog id="search-dialog" aria-label="搜索手册"><div class="searchbox"><input type="search" id="query" aria-label="搜索关键词" placeholder="搜索术语、关键字或页码"><button type="button" id="close-search">关闭</button></div><p class="search-status" id="search-status" aria-live="polite"></p><ol class="results" id="results"></ol></dialog></body></html>'''


def write(path,text):
    path.write_text(text,encoding='utf-8')


def main(partial):
    chunks=json.loads((ROOT/'work/chunks.json').read_text())
    missing=[c['id'] for c in chunks if not (ROOT/'zh'/(c['id']+'.md')).exists()]
    if missing and not partial:raise ValueError(f'Missing {len(missing)} chunks')
    chunks=[c for c in chunks if c['id'] not in missing]
    for path in [OUT,OUT/'read',OUT/'zh',OUT/'assets']:path.mkdir(exist_ok=True)
    for f in ('reader.js','style.css'):shutil.copyfile(ROOT/'web'/f,OUT/f)
    docmap={}; group=defaultdict(list); urls={}; search=[]; images=set(); targets={}; refs={}
    toc_by_page=defaultdict(list)
    printed={}
    for c in chunks:
        cid=c['id'];src=ROOT/'zh'/(cid+'.md')
        raw=src.read_text()
        # Printed contents already gives authoritative Chinese translations of the chapter headings.
        if c['end']<=8:
            for code,txt in re.findall(r'^\s*-\s+(\d+\.\d+)\s+(.+?)\s*…',raw,re.M):
                printed[code]=txt.strip()
        markers=list(STAMPS.finditer(raw))
        if [int(m.group(1)) for m in markers]!=list(range(c['start'],c['end']+1)):raise ValueError(f'Bad page coverage in {cid}')
        pages={}
        for j,m in enumerate(markers):
            page=int(m.group(1)); part=raw[m.end():markers[j+1].start() if j+1<len(markers) else len(raw)].strip()
            pages[page]=part
            urls[page]=f'read/{cid}.html#p{page}'
            for number in re.findall(r'^\[(\d+)\]\s',part,re.M) if page>=1791 else []:
                refs[number]=f'{cid}.html#bib-{number}'
            outside_code=re.sub(r"(?ms)^(`{3,}|~{3,})[^\n]*\n.*?^\1[ \t]*$", "", part)
            for num,label in HEADING.findall(outside_code):
                targets.setdefault(num,f'{cid}.html#sec-{num.replace(".","-")}')
                if num.count('.')==1 and num not in {i[0] for i in toc_by_page[page]}:
                    toc_by_page[page].append((num,printed.get(num,label).strip('*')))
        group[c['section']].append(c)
        docmap[cid]=pages
        shutil.copyfile(src,OUT/'zh'/src.name)
    def chapter_list(root,active=''):
        parts=[]
        for title in SECTIONS:
            cs=group[title]
            if cs:
                cur=' aria-current="true"' if active==title else ''
                parts.append(f'<li><a{cur} href="{root}{urls[cs[0]["start"]]}">{escape(title)}</a></li>')
        return '<aside class="rail" aria-label="章节"><strong>全书章节</strong><ul>'+''.join(parts)+'</ul></aside>'
    def index_images(markup):
        for url in html.fragment_fromstring(markup,create_parent='div').xpath('.//img/@src | .//a[starts-with(@href,"../assets/")]/@href'):
            name=Path(url).name
            if not (ROOT/'assets'/name).is_file():raise ValueError('Missing image '+name)
            images.add(name)
    for i,c in enumerate(chunks):
        used_ids=set()
        cid=c['id']; sec=c['section']; pages=docmap[cid]; title=f'{sec} · PDF {c["start"]}–{c["end"]}'
        body=[]
        for n,md in pages.items():
            markup,txt=render(md)
            markup=reference_links(markup,cid,targets,refs,used_ids,n)
            index_images(markup)
            body.append(f'<a class="page-label" id="p{n}" href="#p{n}">PDF 第 {n} 页</a>'+markup)
            search.append([urls[n],sec,n,txt])
        nav=[]
        for j,arrow in [(i-1,'上一节'),(i+1,'下一节')]:
            if 0<=j<len(chunks):
                t=chunks[j];nav.append(f'<a href="{t["id"]}.html">{arrow} · {escape(t["section"])}（{t["start"]}–{t["end"]}）</a>')
        content=f'<div class="shell">{chapter_list("../",sec)}<main id="main" class="read"><div class="crumb"><a href="../index.html#directory">手册目录</a> / {escape(sec)}</div><h1>{escape(sec)}</h1><p class="range">英文 PDF 第 {c["start"]}–{c["end"]} 页 <a href="../zh/{cid}.md" download>下载本节 Markdown</a></p><article class="article">{"".join(body)}</article><nav class="paging">{"".join(nav)}</nav></main></div>'
        write(OUT/'read'/(cid+'.html'),layout(title,content,'../'))
    menu=[]
    for name in SECTIONS:
        cs=group[name]
        if not cs:continue
        start=cs[0]['start'];end=cs[-1]['end']
        entries=[f'<li><a href="{urls[start]}">从本章开头阅读</a></li>']
        for n in range(start,end+1):
            for num,label in toc_by_page.get(n,[]):
                href='read/'+targets[num] if num in targets else urls[n]
                entries.append(f'<li><a href="{href}">{escape(num)}　{escape(label)}</a></li>')
        menu.append(f'<details><summary>{escape(name)} <small>{start}–{end} 页</small></summary><ul>{"".join(entries)}</ul></details>')
    start=urls.get(21,next(iter(urls.values())))
    link_example=urls.get(24,start)
    content=f'''<main id="main" class="home"><section class="hero"><div><h1>ORCA 中文手册</h1><p>7.0.0 版 · 量子化学计算程序参考手册</p><nav><a class="start" href="{start}">从快速入门开始</a><a href="glossary.html">查术语表</a></nav></div><figure class="specimen"><figcaption><a href="{link_example}">第 1.5 节　水分子的单点能计算</a></figcaption><pre>{escape(HOME_EXAMPLE)}</pre></figure></section><section id="directory"><div class="dir-title"><h2>手册目录</h2><a href="ORCA-7.0.0-zh-Markdown.zip" download>下载全书 Markdown</a><form class="jump"><label>跳至 PDF 页 <input name="page" type="number" required min="1" max="1834"></label> <button>前往</button></form></div><div class="directory">{"".join(menu)}</div></section></main>'''
    write(OUT/'index.html',layout('目录',content,'./'))
    gfile=ROOT/'GLOSSARY.md'
    glossary=gfile.read_text()
    g,_=render(glossary)
    tree=html.fragment_fromstring(g,create_parent='div')
    rows=tree.xpath('.//tbody/tr')
    ids=[]
    for idx,row in enumerate(rows,1):
        cells=row.xpath('./td')
        vals=[' '.join(cell.text_content().split()) for cell in cells]
        gid='term-'+str(idx)
        ids.append(gid);row.set('id',gid)
        search.append(['glossary.html#'+gid,' · '.join(vals[:-1]),0,'　'.join(vals)])
        if vals[-1].isdigit() and int(vals[-1]) in urls:
            cell=cells[-1];cell.clear()
            anchor=html.Element('a',href=urls[int(vals[-1])]);anchor.text=vals[-1];cell.append(anchor)
    expected_terms=sum(max(0, len(block.splitlines())-2) for block in glossary.split('\n\n') if block.startswith('|'))
    if len(rows)!=expected_terms:raise ValueError(f'Glossary table rows: {len(rows)} vs {expected_terms}')
    g=''.join(html.tostring(x,encoding='unicode') for x in tree)
    write(OUT/'glossary.html',layout('中英术语表',f'<div class="shell">{chapter_list("./")}<main class="read" id="main"><article class="article">{g}</article><p><a download href="GLOSSARY.md">下载术语表 Markdown</a></p></main></div>','./'))
    shutil.copyfile(gfile,OUT/gfile.name)
    for name in images:
        dest=OUT/'assets'/name
        if not dest.exists() or (ROOT/'assets'/name).stat().st_mtime>dest.stat().st_mtime:shutil.copy2(ROOT/'assets'/name,dest)
    write(OUT/'search-index.js','window.manualPages='+json.dumps(search,ensure_ascii=False,separators=(',',':'))+';\n')
    write(OUT/'.nojekyll','')
    print(f'Built {len(chunks)} chunks, {len(urls)} pages, {len(images)} images, {len(ids)} glossary entries')

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--partial',action='store_true')
    main(parser.parse_args().partial)
