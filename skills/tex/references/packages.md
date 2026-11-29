# 宏包速查与加载顺序

> 原则：只加载需要的宏包；同一宏包不要用不同选项重复加载（会 `Option clash`）。
> 不确定是否已安装时先 `kpsewhich <package>.sty`。

## 按任务选包

| 任务 | 首选 | 说明 |
| --- | --- | --- |
| 中文文档 | `ctexart` / `ctexrep` / `ctexbook` | 基于 `xeCJK`，必须用 XeLaTeX 或 LuaLaTeX |
| 中文幻灯片 | `ctexbeamer` | 与 `beamer` 相同，额外处理中文 |
| 英文/通用文档 | `article` / `report` / `book` | 可用 pdfLaTeX |
| 页面尺寸与边距 | `geometry` | 类选项 `a4paper` 之外再精细控制 |
| 数学 | `amsmath`, `amssymb`, `mathtools` | `mathtools` 增强 `amsmath` |
| 定理环境 | `amsthm` 或 `ntheorem` | 中文定理名用 `\newtheorem` + `\renewcommand{\proofname}{证明}` |
| 单位与数值 | `siunitx` | `\SI{9.8}{m/s^2}`、`\num{1e6}` |
| 三线表 | `booktabs` | `\toprule` / `\midrule` / `\bottomrule`，行内不要再用 `\hline` |
| 定宽表 | `tabularx` | `\begin{tabularx}{\linewidth}{lX}` |
| 跨页表 | `longtable` | 表头用 `\endhead` |
| 合并单元格 | `multirow` | 与 `booktabs` 配合时注意垂直居中 |
| 插图 | `graphicx` | `\includegraphics[width=\linewidth]{fig.pdf}` |
| 子图 | `subcaption` | `\begin{subfigure}{0.48\linewidth}` |
| 矢量图 | `tikz` + 库 | 库按需 `\usetikzlibrary{...}` |
| 数据图 | `pgfplots` | 设 `compat=1.18`，避免旧版默认行为 |
| 代码 | `listings` 或 `minted` | `minted` 需要 `-shell-escape` 和 Python Pygments |
| 超链接 | `hyperref` | 一般最后加载（`cleveref` 例外，见下） |
| 交叉引用 | `cleveref` | `\cref` / `\Cref`，必须在 `hyperref` 之后加载 |
| 颜色与盒子 | `xcolor`, `tcolorbox` | `tikz` 会加载 `xcolor`，不要用不同选项再加载 |
| 参考文献 | `biblatex` + `biber` | 或 `natbib` + `bibtex` |
| 独立图 | `standalone` | 只输出图，不输出整页 |
| 页眉页脚 | `fancyhdr` | `\pagestyle{fancy}` |
| 附录 | `appendix` 宏包或 `\appendix` | 中文用 `\ctexset{appendix/name={附录}}` |
| 修订标记 | `changes` 或 `trackchanges` | 交付前确认是否保留 |

## 推荐加载顺序

```latex
\documentclass[UTF8,a4paper,11pt]{ctexart}

% 1. 页面
\usepackage{geometry}
% 2. 数学与定理
\usepackage{amsmath,amssymb,mathtools}
\usepackage{amsthm}
% 3. 图、表、代码
\usepackage{graphicx}
\usepackage{booktabs,tabularx,array,multirow}
\usepackage{listings}
% 4. 颜色（在 tikz 之前或由 tikz 加载）
\usepackage{xcolor}
% 5. 超链接（尽量靠后）
\usepackage{hyperref}
\hypersetup{colorlinks=true, linkcolor=blue!60!black, urlcolor=teal}
% 6. cleveref 必须在 hyperref 之后
\usepackage{cleveref}
```

## 常见冲突

- `hyperref` 之前加载的宏包若定义了大量命令，通常没问题；但 `hyperref` 之后再加载某些老宏包可能失效。把 `hyperref` 放在导言区靠后位置。
- `cleveref` 必须在 `hyperref` 之后；`\cref` 依赖它。
- `xcolor` 与 `color` 不要同时加载；`tikz` 已加载 `xcolor`。
- `ctex` 与 `xeCJK` 不要重复配置字体；用 `ctex` 的 `fontset` 选项。
- `fontspec` 只能用于 XeLaTeX/LuaLaTeX，不能用于 pdfLaTeX。
- `unicode-math` 与 `amssymb` 同时使用可能冲突；用 `unicode-math` 时不要加载 `amssymb`，改用 `\symbb` 等。
- `minted` 与 `listings` 不要同时用来排同一段代码；`minted` 需要 `-shell-escape`。
- `biblatex` 与 `natbib` 不要同时加载。
- `subcaption` 与 `subfig`/`subfigure` 不要同时加载。

## 检查安装

```bash
kpsewhich ctex.sty beamer.cls pgfplots.sty biblatex.sty
kpsewhich -var-value TEXMFDIST
tlmgr info <package>
```
