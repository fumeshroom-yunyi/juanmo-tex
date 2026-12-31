# 试卷排版与复刻参考

主规则见 `SKILL.md` §3（铁律）与 §4—§6（工作流、题图）。本文件展开排版细节、最小骨架与 FAQ；与主文件冲突时以 `SKILL.md` 为准。新出卷的卷头 logo、命题规划、难度基准见 `new-exam.md`，自绘题图见 `plot-figure.md`，归档见 `archive.md`。

## 默认口径

- A4、XeLaTeX、中文；面向高中数学、物理、化学、生物、英语。
- 一份 PDF：题目 + 答案；答案另起一页；默认不另出学生版。
- 复刻卷：保留原卷详细评分标准；新出卷：只给标准答案，不写评分标准。
- 交付：代码写进用户给的工作文件夹里的 `.tex`（没有就新建），`.tex`、`.pdf`、同级的题图 PNG 留在文件夹里，只清 `.aux`/`.log`/预览 PNG 等中间产物；**不把完整代码贴在对话里**（见 R12）。
- 题图与 `.tex` **同一文件夹**（不建 `图/` 子目录），插图直接写 `\includegraphics[width=…cm]{001.png}`（见 `SKILL.md` R14）。

## 文档类选择

| 方案 | 适合 | 代价 |
| --- | --- | --- |
| `exam` + `ctex` | 大多数试卷：自动题号、分值、答案、小题 | 英文默认标签需改成中文 |
| `ctexart` + 自定义环境 | 原卷版式特殊、需要逐项控制 | 题号/答案/分值都要自己写 |
| `ctexart` + `enumitem` | 简单练习卷、作业纸 | 无答案开关、无分值汇总 |

优先 `exam`；只有原卷版式明显不兼容时才用 `ctexart` 自己搭。

## 卷型（用户没给结构时的默认蓝图）

按当地卷型调整，不要当成唯一标准。

| 学科 | 常见结构 | 满分/时长 |
| --- | --- | --- |
| 数学 | 单选 8×5=40；多选 3×6=18；填空 3×5=15；解答 5 题 77 | 150 / 120 min |
| 物理 | 单选 7×4=28；多选 3×6=18；实验 2 题 15；计算 4 题 39 | 100 / 75 min |
| 化学 | 单选 14×3=42；非选择 4 题 58 | 100 / 75 min |
| 生物 | 单选 15×2=30；多选 5×4=20；非选择 5 题 50 | 100 / 75 min |
| 英语 | 听力 20×1.5=30；阅读 15×2.5=37.5；七选五 5×2.5=12.5；完形 15×1=15；语法填空 10×1.5=15；写作 15+25=40 | 150 / 120 min |

## 最小骨架（exam + ctex）

```latex
\documentclass[11pt,a4paper]{exam}
\usepackage[UTF8]{ctex}
\usepackage[english]{babel}      % 英语完形填空断字需要
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{needspace}
\usepackage{geometry}
\geometry{top=2.2cm,bottom=2.2cm,left=2.2cm,right=2.2cm}

\pointname{分}
\renewcommand{\choicelabel}{\Alph{choice}.}
\renewcommand{\solutiontitle}{\noindent\textbf{解：}\par}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0.35em}
\linespread{1.15}

% 选择题宏：从 templates/exam-zh.tex 复制 choiceblock 宏（\citem/\choiceblock）到这里
% 英语完形填空宏：从 templates/exam-en.tex 复制 \clozerow 到这里

\begin{document}
\begin{center}
  {\zihao{3}\heiti 2025—2026 学年第一学期期末考试}\\[4pt]
  {\zihao{4}\heiti 数学试卷}
\end{center}

\begin{questions}
\section*{一、选择题（本题共 4 小题，每小题 5 分，共 20 分）}

\question 已知集合 $A=\{1,2,3\}$，$B=\{2,3,4\}$，则 $A\cap B=$
\begin{choiceblock}
  \citem{$\{1\}$}
  \citem{$\{2,3\}$}
  \citem{$\{1,4\}$}
  \citem{$\{1,2,3,4\}$}
\end{choiceblock}

\question[12] 已知函数 $f(x)=x^2-4x+3$。
\begin{parts}
  \part 求函数 $f(x)$ 的对称轴和顶点坐标；
  \part 求 $f(x)$ 在区间 $[0,3]$ 上的最大值和最小值。
\end{parts}
\vspace{6cm}
\end{questions}

\newpage
\section*{参考答案与评分标准}
% 答案按题号排列；复刻卷写全评分标准，新出卷只写标准答案
\end{document}
```

完整可编译版本见 `templates/exam-zh.tex`（数学）与 `templates/exam-en.tex`（英语）。

## 选择题

### 规则

- 选项另起一行，顶格（与题干文字左边界对齐），不得与题干同一行。
- N 个一行 → 两行等分 → 每行 1 个；按实际宽度自动判断。
- 每行等分宽度、左对齐；选项内部可折行。
- 同一份卷子不同题可以不同档；不要为了“整齐”强行统一。

### 写法

```latex
\question 题干
\begin{choiceblock}
  \citem{选项 A}
  \citem{选项 B}
  \citem{选项 C}
  \citem{选项 D}
\end{choiceblock}
```

- 选择题**不写** `\question[分值]`：分数只写在题型标题里（“每小题 5 分，共 40 分”），见 R8。

- 强制档位：`\begin{choiceblock}[4]`、`[2]`、`[1]`；只在自动判断不符合原卷时用。
- 选项是图：`\citem{\includegraphics[width=1.8cm]{003a.png}}`（与 `.tex` 同级，只写文件名）。
- 整题不希望跨页：`\needspace{6\baselineskip}` 放在 `\question` 前。
- 不要用 `oneparchoices`（强制一行）、不要用 `tasks` + `\item` 同行（题号叠印）。

### 选项标签

默认 `A.`、`B.`、`C.`、`D.`。原卷用 `(A)` 时，把宏里的 `\@Alph...#1.\enspace` 改成 `(\@Alph...#1)\enspace`。

## 英语完形填空

- 题号与选项在同一行；选项不顶格（从题号后开始）；四列等分整行。
- 这是选择题的唯一例外；其余英语选择题（听力、阅读）仍按“另起一行、顶格、4/2/1”。
- **不要把分值写成 `\question[1.5]`**：分值印在题号行会占掉约 43pt，四列会溢出。分值写在 section 标题里。选择题、填空题一律不在题号旁标分（R8）。
- 导言区需要 `\usepackage[english]{babel}`。

```latex
\section*{第一节 完形填空（共 15 小题，每小题 1 分，满分 15 分）}
\question \clozerow{truth}{adventure}{companionship}{knowledge}
\question \clozerow{new}{familiar}{wrong}{different}
```

`\clozerow` 定义见 `templates/exam-en.tex`。长单词仍放不下时，用 `\hyphenation{...}` 或 `\-` 指定断点。

## 七选五

- A—G 是共享选项框，不是每题四个选项，不套用 4/2/1。
- 选项框放在阅读材料之后，常用 2 列或 4 列；选项顶格、左对齐。
- 题目正文只写空格编号（如 `36. ______`），答案页写对应字母。

```latex
\noindent
\begin{minipage}[t]{0.48\linewidth}
A. \quad ...\\
B. \quad ...\\
C. \quad ...\\
D. \quad ...
\end{minipage}\hfill
\begin{minipage}[t]{0.48\linewidth}
E. \quad ...\\
F. \quad ...\\
G. \quad ...
\end{minipage}
```

## 填空题

```latex
\question 若 $a+b=3$，则 $a^2+2ab+b^2=\underline{\hspace{2.5cm}}$。

% 更整齐的答题线
\makebox[2.5cm]{\hrulefill}
```

填空题题号旁不标分，分数写在题型标题里；多个空分别给宽度，同一份卷子尽量统一横线长度。

## 解答题答题区

```latex
\question[12] 已知函数 $f(x)=x^2-2x$。
\begin{parts}
  \part 求对称轴；
  \part 求在区间 $[0,3]$ 上的最值。
\end{parts}

% 固定高度空白
\vspace{6cm}

% 或带框答题区
\noindent\framebox[\linewidth]{\rule{0pt}{6cm}}
```

解答题只在题号旁标该题总分（`\question[12]`），**各小问不标分**——`\part` 不带可选参数。需要分步给分时，在**答案页**写步骤分，不要在题目页的小问上标分。

## 答题卡

选择题作答区排成「题号」+「答案」两行的**一张合并表**，单选在前、多选在后，题号连排（8 单选 + 3 多选
= 1—11 连排），不拆成两张表、不左右并排、不重复标题。表上方只留**一行**题型标题把区间交代清楚，
考生靠题号判断哪几题多选。**不画** A/B/C/D 空心圆、方框、椭圆等涂卡格。

```latex
% 答题卡 · 选择题作答表（单选 + 多选合并成一张，题号连排）
% 示例：数学卷 8 单选 + 3 多选 = 11 题；多选格宽 2em 够写“ABD”
\begin{center}
\zihao{-5}
\renewcommand{\arraystretch}{1.9}
\begin{tabular}{|c|c|c|c|c|c|c|c|c|c|c|c|}
\hline
题号 & 1 & 2 & 3 & 4 & 5 & 6 & 7 & 8 & 9 & 10 & 11 \\
\hline
答案 & \makebox[2em]{} & \makebox[2em]{} & \makebox[2em]{} & \makebox[2em]{} & \makebox[2em]{} & \makebox[2em]{} & \makebox[2em]{} & \makebox[2em]{} & \makebox[2em]{} & \makebox[2em]{} & \makebox[2em]{} \\
\hline
\end{tabular}
\end{center}
```

- 容量（A4、左右 2.2cm、`\zihao{-5}`、答案格 `2em`）：**≤13 题**排一行很宽松，**14 题**正好满宽；
  **≥15 题**（如生物 15 单选 + 5 多选 = 20 题）按每段 **10 题**折成上下两段（1—10、11—20），
  每段各一个 `tabular`，题号接着往下排，段间不留题型分界、不重复标题。**折行只按题数切，不按题型切**。
- 表格用细实线或 `booktabs` 三线表，`\arraystretch{1.9}`；答案格统一 `2em`，不要为省宽收窄到 `1.2em`。
- 放不放得下看日志里的 `Overfull \hbox`，不要靠 `\hspace{-…}` 硬挤。需要考生自己写题号时，
  把「答案」行改成空行留白，不要加涂卡区列。学号、姓名、班级等表头按常规答题卡留白。
- 只管答题卡的作答区：题目页选项仍按 `choiceblock` 三档（另起一行、顶格），不要因为“要填表格”
  就把题目页选项改成表格。

## 图

- 题图与 `.tex` 放同一文件夹（不建 `图/` 子目录）；先 `ls` 看实际文件名，不猜命名；新卷用三位题号 `003.png`。
- **题图先按学科分流（R24）**：**物化生按学科、图类固定分流，不再逐题询问**——物理：实验题截原图、有物体的 sculta 画 3D 截高清图（R27）、函数图像 Python、其余 TikZ；生物：全部截原图；化学：装置图 sculta 3D（R27）、现象图截原图、其余 TikZ（R28）。按分流截取时只裁该题图（去题干文字、题号与相邻题，不整页贴），保存为 `.tex` 同级文件、裸文件名引用。
- **数学、英语，以及物化生按分流自绘时，按来源分（R24）**：**复刻原卷、题录入资料库**时一律自绘——
  依据题干条件与原图（原卷图、题库图、连接器图）重画，原图只当读数依据，函数图象、圆锥曲线、立体几何、
  统计图用 matplotlib，电路图、实验装置、程序框图、示意图、生物结构图用 TikZ（画法见 `plot-figure.md`）；
  **新出卷**从资料库选题的，直接沿用资料库 `图` 里的归档题图（复制到工作文件夹、按 R14 命名），
  从三陶AI题库或学科网连接器取来的题一律自绘。
- **自绘口径下不允许截取原图里的图**：不裁剪、不截图、不整页贴进 `.tex`，没有白名单例外；实物照片、
  显微/电镜照片、地图与景观图、历史统计图同样画成示意图/矢量图并保留关键标注与数据。读不准就放大原图放
  `build/` 当读数参照后重画，不许以“画不出/会失真/是照片”为由退回截取。
- 自绘图宽写脚本打印的 `width=…cm`，不换 `r\linewidth`，只给 `width` 或 `height` 之一；复刻卷图号按原号标（R6）。

```latex
\begin{center}
  \includegraphics[width=0.42\linewidth]{003.png}
\end{center}
```

文字绕图：`wrapfig`；自绘题图不写 `trim` 裁原图（物化生按分流截取的题图可用 `trim=… clip`）。

## 页眉页脚与密封线

用 `exam` 文档类时不要加载 `fancyhdr`（会与 `\lhead` 等命令冲突）：

```latex
\usepackage{lastpage}
\pagestyle{headandfoot}
\header{\small 左页眉}{}{\small 右页眉}
\footer{}{\small 第 \thepage 页\quad 共 \pageref{LastPage} 页}{}
\headrule
\footrule
```

密封线（每页左侧竖排文字 + 虚线）：

```latex
\usepackage{tikz}
\newcommand{\sealline}{%
  \begin{tikzpicture}[remember picture, overlay]
    \node[rotate=90, anchor=south, font=\small]
      at ([xshift=1.0cm, yshift=-2cm]current page.west)
      {学校\hspace{2em}班级\hspace{2em}姓名\hspace{2em}考号};
    \draw[dashed] ([xshift=2.0cm]current page.north west)
      -- ([xshift=2.0cm]current page.south west);
  \end{tikzpicture}%
}
```

用 `\AddToHook{shipout/background}{\sealline}` 每页调用；`remember picture` 需要编译两遍。

## 答案页

- `\end{questions}` 之后 `\newpage`，再写答案标题。
- 复刻卷：`\section*{参考答案与评分标准}`；新出卷：`\section*{参考答案}`。
- 题目页不标注答案；答案统一在最后一页。
- 选择题按题号顺序列字母；多选列全；填空写结果；解答/实验按详略规则。
- 答案页与题目在同一份 PDF，不另出答案文件。

```latex
\newpage
\section*{参考答案与评分标准}

\noindent\textbf{一、选择题（每小题 5 分）}
\begin{enumerate}[label=\arabic*., leftmargin=2em]
  \item B \quad 2. C \quad 3. A \quad 4. D
\end{enumerate}

\noindent\textbf{二、填空题}
\begin{enumerate}[label=\arabic*., leftmargin=2em, start=5]
  \item $3$ \quad 6. $9$
\end{enumerate}
```

## 复刻工作流（原图 → LaTeX）

1. **整理原图**：每页单独一张，命名 `original-01.png`；保留原图不覆盖。
2. **结构清单**：题号、题型、分值、题干、选项、图、答案、评分标准；用 Markdown 表格。
3. **量版式**：纸张、边距、字号、行距、栏数、题号样式、页眉页脚、密封线、每页题量。
4. **图资产**：按 R24 分学科、图类固定分流，不再逐题询问——物理实验题截原图、物体图 sculta 画 3D 截高清图（R27）、函数图像 Python 自绘、其余 TikZ；生物全部截原图；化学装置图 sculta 3D（R27）、现象图截原图、其余 TikZ 内联（R28）；数学等按题干条件与原图读出参数、用 matplotlib/TikZ 自绘，PNG 与 `.tex` 同目录（不建 `图/`），不得裁剪/截图原图，读不准就放大原图放 `build/` 当参照再画；物化生按分流截取原图的，只裁该题图本身存同目录、裸文件名引用，不整页贴。
5. **搭骨架**：工作文件夹里已有 `.tex` 就直接写；没有才从 `templates/exam-zh.tex` 复制一份进去，先录 1—2 题，编译预览。
6. **逐题录入**：每 5—10 题编译一次；选择题用 `choiceblock`。
7. **视觉比对**：`pdfpreview.py` 逐页转 PNG；`magick montage` 左右对照。
8. **先全局后局部**：先调 `geometry`、字号、`\parskip`、选项间距，再调单题。
9. **答案页**：另起一页；复刻卷按原卷评分标准抄全。
10. **交付**：文件留在工作文件夹（`.tex`、`.pdf`、同级题图 PNG），只清中间产物；不把代码贴进对话。

## 常见问题

| 现象 | 原因 | 修法 |
| --- | --- | --- |
| 选择题选项和题干挤在同一行 | 用了 `oneparchoices` 或手动 `\choice` | 改用 `choiceblock`，选项另起一行 |
| 选项一行放不下、挤成两半 | 没有按实际宽度判断 | 用 `choiceblock` 自动判断；必要时 `[2]`/`[1]` |
| 完形填空四列溢出 | 用了 `\question[1.5]`，分值占了题号行 | 改 `\question`，分值写 section 标题 |
| 完形填空选项顶格了 | 用了普通选项宏 | 用 `\clozerow`，从题号后开始 |
| 题号与第一列叠印 | `\item \begin{tasks}` 写在同一行 | 改用 `\clozerow` 或把选项另起一行 |
| 选项组被拆到两页 | 竖排选项使单题变高 | 题号前加 `\needspace{5\baselineskip}` |
| 题图模糊、字比卷面小 | 截取原图上卷，或自绘图乱改 `width` | 按 R24：物化生按学科、图类分流，自绘口径下重绘并按脚本打印的 `width=…cm` 插入；按分流裁图时按「R24 裁图口径」精细裁（边界紧贴、不切内容、先校正、不缩放变形） |
| 图片被拉伸 | 同时给了 `width` 和 `height` | 只给一个，保持比例 |
| 总页数显示“??” | 需要第二遍编译 | 用 `latexmk`（`texbuild.py` 已处理） |
| 中文字体不统一 | 混用 `\heiti` 与默认字体 | 统一 ctex 字体集；正文宋体、标题黑体 |
| 题号从 1 重新开始 | 分段用了多个 `questions` | 用 `\begingradingrange` 或继续同一环境 |
| 密封线遮住文字 | 边距太小 | 增大 `geometry` 左边距，或把密封线放在页边距内 |
| 编译后 PDF 是空白/乱码 | 用 `pdflatex` 编译了 `ctex` | 改用 `xelatex` |
| 同一错误反复出现 | 没有最小化复现 | 复制主文件，注释掉一半内容，确认触发片段 |

## 版权与使用边界

复刻经典卷子仅用于教学、备课与内部教研；保留原卷出处，不把复刻件公开传播或用于商业用途。用户提供原图时，只处理用户有权使用的材料。
