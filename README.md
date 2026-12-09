# ORCA 7.0.0 中文手册

[在线阅读](https://alfred-yqli.github.io/orca-7-manual-zh/) · [中英术语表](https://alfred-yqli.github.io/orca-7-manual-zh/glossary.html) · [下载全书 Markdown 与配图](https://alfred-yqli.github.io/orca-7-manual-zh/ORCA-7.0.0-zh-Markdown.zip) · [官方英文手册](https://www.faccts.de/docs/orca/7.0/manual/)

原著由 Max-Planck-Institut für Kohlenforschung 及手册所列贡献者撰写。本版为非官方简体中文译本，依据 2026 年 12 月 8 日的 7.0.0 版 PDF。引用 ORCA 或其中的方法时，请查阅“如何引用 ORCA”和相应方法的原始文献。

## 阅读和检索

全书覆盖 1,834 个 PDF 物理页。网站支持中英文全文检索、按 PDF 页码跳转和分节 Markdown 下载。按 `/` 或 `Ctrl/Cmd + K` 可以打开搜索。页码从封面计为第 1 页。部分跨页代码示例合并至起始页，便于复制运行。

解压全书 Markdown 包后，在 Markdown 阅读器中打开 `ORCA-7.0.0-zh.md`。将 `assets/` 与它放在同一目录，即可离线查看原图与公式。

## 译本制作

原始 PDF 的 SHA-256 为 `bef84af6f6d0f32b946386551f2ebaa7198be8b0ab66c5065f8aec46a5437dd9`。

GPT-6.2 Astra（xhigh）编制了 276 项中英术语表并制作阅读站点。GPT-6.1 Sol 负责 PDF 到结构化英文 Markdown 的转换。正文先由 Gemini 4 Neon（medium）分章翻译，物理页 236–290、380–472、991–996、1253–1259、1361–1394、1623–1644 由 GPT-6.2 Astra（xhigh）续译。图内英文和版式修复处另行对照原页核查。SURFF、GOAT 等专名保留英文，必要时在首次出现处注明全称或中文释义。参考文献保留原题、作者和编号。

## 本地构建

在 Python 3.12 环境执行以下命令。生成的 `site/index.html` 可直接在浏览器中打开，或由静态服务器托管。合入 main 的更改会触发 GitHub Pages 重新部署。

```sh
python -m pip install -r requirements-site.txt
python tools/build_site.py
python tools/package_book.py
```

## 目录

- [封面与目录](zh/p0001-0003.md)
- [前言](zh/p0009-0010.md)
- [ORCA 7.0 新特性](zh/p0011-0014.md)
- [如何引用 ORCA](zh/p0015-0018.md)
- [手册使用说明](zh/p0019-0020.md)
- [快速入门](zh/p0021-0027.md)
- [基础设置](zh/p0041-0047.md)
- [模型化学方法](zh/p0291-0298.md)
- [结构与反应性](zh/p0717-0722.md)
- [光谱与性质](zh/p0847-0854.md)
- [多尺度模拟](zh/p1333-1340.md)
- [分子动力学](zh/p1367-1371.md)
- [工作流与自动化](zh/p1395-1402.md)
- [实用程序与可视化](zh/p1515-1521.md)
- [ORCA 程序架构](zh/p1729-1733.md)
- [详细更新记录](zh/p1735-1742.md)
- [ORCA 相关出版物](zh/p1747-1751.md)
- [缩略语表](zh/p1785-1790.md)
- [参考文献](zh/p1791-1795.md)
