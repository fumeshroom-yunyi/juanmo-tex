# 常用配方

每个配方都是可直接粘贴的最小片段。按项目的文档类与已有导言区调整。

## 新建一篇中文文章

从 `templates/article-zh.tex` 复制，改标题、作者、摘要即可。
不要从空白文件手写导言区，模板已包含正确的加载顺序。

## 最小可编译文档

```latex
\documentclass{article}
\begin{document}
Hello, \LaTeX.
\end{document}
```

排查问题时先用最小文档确认工具链，再把内容逐段搬回来。

## 页面、行距、页码

```latex
\usepackage{geometry}
\geometry{a4paper, margin=2.5cm}
\linespread{1.25}
\pagestyle{plain}          % 页脚居中页码
\pagenumbering{roman}      % 前言部分用罗马数字
\pagenumbering{arabic}     % 正文切换回阿拉伯数字
```

页眉页脚：

```latex
\usepackage{fancyhdr}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\leftmark}
\fancyhead[R]{\thepage}
\renewcommand{\headrulewidth}{0.4pt}
```

## 双栏与单栏混排

```latex
\documentclass[twocolumn]{article}
...
\onecolumn
% 单栏内容（如大表、大图）
\twocolumn
```

双栏中的宽图表：

```latex
\begin{figure*}   % 跨双栏
  ...
\end{figure*}
```

## 目录、摘要、附录

```latex
\tableofcontents
\listoffigures
\listoftables

\begin{abstract}
摘要内容。
\end{abstract}

\appendix
\section{补充材料}\label{app:extra}
```

中文附录名：

```latex
\ctexset{appendix/name={附录}}
```

## 定理与证明

```latex
\usepackage{amsthm}
\newtheorem{theorem}{定理}[section]
\newtheorem{lemma}[theorem]{引理}
\newtheorem{definition}[theorem]{定义}
\renewcommand{\proofname}{证明}

\begin{theorem}\label{thm:main}
  结论。
\end{theorem}
\begin{proof}
  证明过程。
\end{proof}
```

需要可共享编号的“假设”环境时，同样用 `[theorem]` 绑定计数器。

## 参考文献完整示例

`refs.bib`：

```bibtex
@article{knuth1984,
  author  = {Knuth, Donald E.},
  title   = {Literate Programming},
  journal = {The Computer Journal},
  year    = {1984},
  volume  = {27},
  number  = {2},
  pages   = {97--111},
}
```

`biblatex` + `biber`：

```latex
\usepackage[backend=biber,style=numeric]{biblatex}
\addbibresource{refs.bib}
...
正文引用 \cite{knuth1984}。
...
\printbibliography[title={参考文献}]
```

传统 BibTeX：

```latex
\bibliographystyle{plain}
\bibliography{refs}
```

编译顺序：`xelatex → biber → xelatex → xelatex`（BibTeX 把 `biber` 换成 `bibtex`）。
`texbuild.py` 的 `latexmk` 驱动会自动完成。

## 拆分长文档

`main.tex`：

```latex
\documentclass[UTF8]{ctexbook}
\begin{document}
\frontmatter
\tableofcontents
\mainmatter
\include{chapters/ch1}
\include{chapters/ch2}
\backmatter
\end{document}
```

- `\include` 会另起一页，适合章；`\input` 不另起页，适合节或片段。
- 只编译某章：`\includeonly{chapters/ch1}`。
- 子文件不要写 `\documentclass` 和 `\begin{document}`。

## 插入已有 PDF 页面

```latex
\usepackage{pdfpages}
\includepdf[pages=-, pagecommand={\thispagestyle{plain}}]{signed-form.pdf}
```

## 超链接与邮箱

```latex
\usepackage{hyperref}
\href{https://example.com}{示例网站}
\url{https://example.com}
\href{mailto:a@b.com}{a@b.com}
```

`\url` 中的特殊字符（`#`、`%`、`&`）无需转义；普通文本中的这些字符仍需转义。

## 脚注、边注

```latex
正文\footnote{脚注内容。}
\usepackage{marginnote}
正文\marginnote{边注内容。}
```

表格中的脚注用 `threeparttable` 的 `\tnote{}`，避免脚注跑到页底。

## 水印与背景

```latex
\usepackage{draftwatermark}
\SetWatermarkText{草稿}
\SetWatermarkScale{1.2}
```

或 TikZ `background` 库画整页背景。

## 修订标记

```latex
\usepackage{changes}
\added{新增内容}
\deleted{删除内容}
\replaced{新}{旧}
```

交付前确认是否需要 `final` 选项隐藏修订标记：

```latex
\usepackage[final]{changes}
```

## 版本兼容

旧模板在新 TeX Live 上报错时，可临时回退内核行为：

```latex
\usepackage{latexrelease}
\RequirePackage[2020-10-01]{latexrelease}
```

这是权宜之计；长期应修模板或更新宏包。

## 中英文混排的引号

```latex
“中文引号”
``English quotes''
```

不要用键盘直引号 `"..."` 代替英文引号；XeLaTeX 下它会显示为直引号。

## 快速检查 PDF

```bash
# 页数与文件大小
python -c "import re;print(re.search(r'Output written on .*?\((\d+) pages?', open('main.log', encoding='utf-8', errors='replace').read()).group(1))"
```

更推荐直接看 `texbuild.py` 的输出，它已报告页数、警告数与 PDF 路径。

## 批量编译多个文档

```bash
for f in *.tex; do
  case "$f" in
    *-zh.tex) python <skill>/scripts/texbuild.py "$f" --outdir build ;;
  esac
done
```

每个文档独立 `outdir` 时要分别指定，避免同名 `.aux` 互相覆盖。
