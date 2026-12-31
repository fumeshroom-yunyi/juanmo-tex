# 图、表、公式、代码

## 插图

```latex
\usepackage{graphicx}
\graphicspath{{figures/}}   % 相对主文件

\begin{figure}[htbp]
  \centering
  \includegraphics[width=0.8\linewidth]{result.pdf}
  \caption{结果对比}\label{fig:result}
\end{figure}
```

- **试卷题图另按一条口径**：题图 PNG 与主 `.tex` **放在同一文件夹**，直接 `\includegraphics[width=6cm]{001.png}`——只写文件名，不建 `图/` 子目录、不配 `\graphicspath`（`SKILL.md` R14）；数学等及自绘口径下复刻卷/录库题图自绘、新卷资料库选题可沿用归档题图、外部题库题自绘，不用 `trim` 截取原卷图；**物化生按学科、图类固定分流（R24）：物理实验题截原图、物体图 sculta 3D 截高清图（R27）、函数图像 Python、其余 TikZ；生物全部截原图；化学装置图 sculta 3D、现象图截原图、其余 TikZ（R28）——不再逐题询问**，按分流截取原图时可用 `trim=… clip`。上面的 `\graphicspath{{figures/}}` 只用于论文、报告这类图多的项目。
- 矢量图用 PDF（TikZ、Inkscape、matplotlib 导出），位图用 PNG/JPG。
- 不要用 EPS，除非走 `latex → dvips` 老流程。
- 只写宽度时保持宽高比；需要裁剪用 `trim=left bottom right top, clip`。
- 图片文件缺失时 `\includegraphics` 会报错；先确认路径与扩展名。

### 子图

```latex
\usepackage{subcaption}
\begin{figure}[htbp]
  \centering
  \begin{subfigure}{0.48\linewidth}
    \includegraphics[width=\linewidth]{a.pdf}
    \caption{方法 A}\label{fig:a}
  \end{subfigure}\hfill
  \begin{subfigure}{0.48\linewidth}
    \includegraphics[width=\linewidth]{b.pdf}
    \caption{方法 B}\label{fig:b}
  \end{subfigure}
  \caption{两种方法对比}\label{fig:compare}
\end{figure}
```

引用子图用 `\cref{fig:a}`（需 `cleveref`）。

## 表格

三线表：

```latex
\usepackage{booktabs}
\begin{table}[htbp]
  \centering
  \caption{实验结果}\label{tab:result}
  \begin{tabular}{lrr}
    \toprule
    方法 & 准确率 & 耗时 \\
    \midrule
    基线 & 85.2\% & 10\,s \\
    本文 & 91.7\% & 9\,s \\
    \bottomrule
  \end{tabular}
\end{table}
```

- 每行以 `\\` 结尾，否则会 `Misplaced \noalign`。
- 不要混用 `\hline` 与 `booktabs` 的规则线。
- 定宽自动换行：`\begin{tabularx}{\linewidth}{lX}`。
- 跨页：`longtable` + `\endhead`。
- 数字对齐：`siunitx` 的 `S` 列：

```latex
\usepackage{siunitx}
\begin{tabular}{l S[table-format=2.1] S[table-format=2.0]}
  \toprule
  方法 & {准确率 (\%)} & {耗时 (s)} \\
  \midrule
  基线 & 85.2 & 10 \\
  本文 & 91.7 & 9 \\
  \bottomrule
\end{tabular}
```

- 表头含单位时用花括号包住，避免 `siunitx` 把它当数字。
- 宽表缩小：`\resizebox{\linewidth}{!}{...}`（慎用，字会变小）；更好的是换 `tabularx` 或横置 `sidewaystable`。

## 数学

```latex
\usepackage{amsmath,amssymb,mathtools}

\begin{equation}\label{eq:loss}
  \mathcal{L}(\theta) = \frac{1}{N}\sum_{i=1}^{N}
    \left\| f_\theta(x_i) - y_i \right\|_2^2 + \lambda \|\theta\|_2^2.
\end{equation}

\begin{align}
  a &= b + c, \label{eq:a}\\
  d &= e - f. \label{eq:b}
\end{align}

\begin{cases}
  x, & x \ge 0,\\
  -x, & x < 0.
\end{cases}
```

- 多行对齐用 `align`，不要用连续 `equation`。
- 只有一行且不编号用 `equation*` 或 `\[ ... \]`。
- 自定义算子：`\DeclareMathOperator{\argmax}{arg\,max}`。
- 矩阵：`pmatrix` / `bmatrix` / `vmatrix`。
- 公式中的中文：`\text{其中 } x > 0`。
- 编号与引用：`\label` 放在公式内部；`\cref{eq:a}` 输出“式 (1)”。

## TikZ

```latex
\usepackage{tikz}
\usetikzlibrary{arrows.meta,positioning,calc,shapes.geometric,fit,backgrounds}

\begin{tikzpicture}[
  node distance=12mm and 16mm,
  box/.style={draw, rounded corners=2pt, align=center,
              minimum width=28mm, minimum height=9mm, fill=blue!5},
  arrow/.style={-{Stealth}, thick},
]
  \node[box] (a) {输入};
  \node[box, right=of a] (b) {模型};
  \draw[arrow] (a) -- (b);
\end{tikzpicture}
```

- 用 `positioning` 的 `right=of a`，不要手算坐标。
- 样式集中在 `\tikzset{...}`，避免每个节点重复。
- 编译变慢时用 `\usetikzlibrary{external}` + `\tikzexternalize`，或把图拆成 `standalone` 单独编译。
- 独立图模板：`templates/standalone-tikz.tex`。
- 中文字体在 TikZ 中由文档类统一处理；standalone 中需要 `\usepackage{ctex}`。

## pgfplots

```latex
\usepackage{pgfplots}
\pgfplotsset{compat=1.18}

\begin{figure}[htbp]
  \centering
  \begin{tikzpicture}
    \begin{axis}[
      width=0.75\linewidth,
      xlabel={$x$}, ylabel={$y$},
      grid=major,
      legend pos=north west,
    ]
      \addplot[blue, thick, domain=0:2*pi, samples=200] {sin(deg(x))};
      \addlegendentry{$\sin x$}
    \end{axis}
  \end{tikzpicture}
  \caption{正弦曲线}\label{fig:sin}
\end{figure}
```

- 外部数据：`\addplot table[x=x,y=y]{data.dat};` 或 `\addplot table {data.csv};`
- 大数据不要内联坐标，放 `.dat`/`.csv` 文件。
- 中文标签需要 ctex；PDF 中字体由 pgfplots 使用文档字体。

## 代码块

`listings`（轻量、无需 shell-escape）：

```latex
\usepackage{listings}
\usepackage{xcolor}
\lstset{
  basicstyle=\ttfamily\small,
  keywordstyle=\color{blue!70!black},
  commentstyle=\color{green!40!black},
  numbers=left,
  numberstyle=\tiny\color{gray},
  frame=single,
  breaklines=true,
  columns=fullflexible,
  keepspaces=true,
}
\begin{lstlisting}[language=Python, caption={示例}]
def f(x):
    return x + 1
\end{lstlisting}
```

`minted`（更好的高亮，需要 `--shell-escape` 和 Pygments）：

```latex
\usepackage{minted}
\begin{minted}[linenos, fontsize=\small]{python}
def f(x):
    return x + 1
\end{minted}
```

`texbuild.py main.tex --shell-escape` 开启所需权限。

## 浮动体位置

`[htbp]` 是常用组合；论文模板可能要求 `[t]` 或固定位置。
图太多时用 `\clearpage` 或 `placeins` 宏包的 `\FloatBarrier` 阻止浮动体越界。
