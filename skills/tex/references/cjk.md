# 中文排版

## 引擎与文档类

首选 **XeLaTeX + ctex**：

```latex
% !TEX program = xelatex
\documentclass[UTF8,a4paper,11pt]{ctexart}
```

| 文档类 | 用途 |
| --- | --- |
| `ctexart` | 文章、报告 |
| `ctexrep` | 分章报告 |
| `ctexbook` | 书籍、学位论文 |
| `ctexbeamer` | 中文幻灯片 |

不要用 pdfLaTeX 配 `CJK`/`ctex` 的老方案（除非维护旧项目）。LuaLaTeX 也可用，但 XeLaTeX 对中文生态兼容性最好。

## 字体

`ctex` 会自动选择字体集，Windows 上通常是宋体/黑体/楷体/仿宋。需要可移植时：

```latex
\documentclass[UTF8,fontset=fandol]{ctexart}  % 使用 TeX Live 自带 Fandol 字体
```

手动指定（XeLaTeX）：

```latex
\setCJKmainfont{SimSun}[BoldFont=SimHei, ItalicFont=KaiTi]
\setCJKsansfont{SimHei}
\setCJKmonofont{FangSong}
\setmainfont{Times New Roman}   % 英文正文
```

字体名必须是系统可识别的名称。查字体：

```bash
fc-list :lang=zh family | sort -u | head -30
```

Windows 没有 `fc-list` 时，字体名用中文或英文全名（如 `SimSun`、`Microsoft YaHei`）。

## 常用中文命令

```latex
\textbf{加粗} \textit{斜体} \underline{下划线}
{\heiti 黑体} {\kaishu 楷体} {\fangsong 仿宋} {\lishu 隶书} {\youyuan 幼圆}
```

这些命令依赖 ctex 的字体集；改用 Fandol 时 `\lishu`、`\youyuan` 可能不可用。

## 标点与断行

- 中文标点直接输入：，。；：！？（）《》“”‘’
- 中英文之间由 ctex 自动处理间距，不要手动加空格。
- 禁止断行：`\mbox{...}`；允许断行：`\-`。
- 段落缩进由 ctex 设置；不要再用 `indentfirst`。
- 行距：`\linespread{1.5}` 或 `\usepackage{setspace}\onehalfspacing`。
- 首行缩进：`\setlength{\parindent}{2em}`。

## 章节标题格式

```latex
\ctexset{
  section = {
    format = \Large\bfseries\centering,
    name = {第,节},
    number = \chinese{section},
  },
  subsection = {format = \large\bfseries},
}
```

通常保持默认即可；学位论文按学校模板要求设置。

## 中英文混排的公式与单位

```latex
重力加速度 $g = 9.8\,\mathrm{m/s^2}$。
质量 $m$ 与速度 $v$ 的关系为 $E = mc^2$。
```

- 数学模式中的文字用 `\text{...}`，不要直接写中文（可能字体不一致）。
- 单位用 `siunitx`：`\SI{9.8}{m/s^2}`、`\SI{25}{\celsius}`。
- 变量用斜体，单位用正体：`$v$ (m/s)` 或用 `siunitx`。

## 中文参考文献

`biblatex` + `biber`：

```latex
\usepackage[backend=biber,style=numeric]{biblatex}
\addbibresource{refs.bib}
...
\printbibliography[title={参考文献}]
```

需要国标样式时安装 `biblatex-gb7714-2015`：

```latex
\usepackage[backend=biber,style=gb7714-2015]{biblatex}
```

传统方式：

```latex
\bibliographystyle{plain}
\bibliography{refs}
```

中文 bib 条目建议加 `language = {zh}` 或按样式要求补 `author` 的中文名。

## 中文代码块

`listings` 对中文支持有限。两种可靠做法：

1. 用 `minted`（XeLaTeX + `--shell-escape`）：
   ```latex
   \usepackage{minted}
   \begin{minted}[fontsize=\small, linenos]{python}
   # 中文注释
   print("你好")
   \end{minted}
   ```
2. 用 `tcolorbox` + `listings`，设置 `\lstset{basicstyle=\ttfamily\small, extendedchars=false}`，并给代码块选用支持中文的等宽字体（如 `FangSong` 或 `Noto Sans Mono CJK SC`）。

## 常见中文问题

| 现象 | 原因 | 修法 |
| --- | --- | --- |
| 中文不显示/空白 | 用了 pdfLaTeX | 换 XeLaTeX |
| 中文乱码 | 源文件不是 UTF-8；旧 `CJK` 配置 | 保存为 UTF-8；用 ctex |
| 缺字方框 | 字体缺字形 | 换 `fontset=fandol` 或指定完整中文字体 |
| 中文书名号在 PDF 书签中乱码 | pdfLaTeX + hyperref | 用 XeLaTeX；`hyperref` 加 `unicode` |
| 段落没有首行缩进 | 手动设了 `\parindent=0pt` | 恢复 `2em` |
| 中文断行奇怪 | 长英文串/URL | `\url{}`、`\seqsplit{}` 或 `\sloppy` |
