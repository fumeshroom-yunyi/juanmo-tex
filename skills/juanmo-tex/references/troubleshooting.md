# 编译错误诊断与修复

先跑 `python <skill>/scripts/logscan.py main.log --context 2`，不要直接通读 `.log`。
日志里的第一个错误往往才是根因；后面的错误可能是连锁反应。

## 错误 → 原因 → 修法

| 日志信息 | 常见原因 | 修法 |
| --- | --- | --- |
| `Undefined control sequence` | 命令拼错；宏包没加载；命令需要参数 | 对照 `references/packages.md` 加宏包；检查拼写与反斜杠 |
| `Missing $ inserted` | 正文里出现 `_`、`^`、`&`、`%`、`#` 等特殊字符 | 用 `\_` `\&` `\%` `\#`，或把公式放进 `$...$` |
| `Missing \begin{document}` | 导言区出现正文内容；`\maketitle` 写在导言区 | 把内容移到 `\begin{document}` 之后 |
| `File '...' not found` | 路径错误；扩展名不对；文件不在编译目录 | 用相对主文件的路径；`\graphicspath{{figures/}}`；`kpsewhich` 查宏包 |
| `LaTeX Error: Environment ... undefined` | 环境名拼错；宏包缺失 | 检查 `\begin{...}` 拼写；加载对应宏包 |
| `Option clash for package ...` | 同一宏包被不同选项加载两次 | 只加载一次；把选项合并到第一次 |
| `Runaway argument` / `Too many unclosed groups` | 花括号不配对；`\newcommand` 参数写错 | 逐层检查最近的 `\begin`/`\end` 与 `{}` |
| `Misplaced \noalign` | 表格行末尾缺 `\\`；在 `\toprule` 前插入内容 | 每行以 `\\` 结束；规则命令紧跟 `\\` 或 `\begin` |
| `Extra alignment tab has been changed to \cr` | 某行列数超过列格式 | 对齐 `&` 数量与 `{lrr}` 列数 |
| `LaTeX Warning: Reference ... undefined` | 需要第二次编译；标签拼错 | 重跑一次；检查 `\label` 位置（在 `\caption`/`\section` 后） |
| `Citation ... undefined` | 需要 BibTeX/Biber；bib 键不存在 | `biber main` 后再编译；检查 `.bib` 键名 |
| `There were undefined references` | 同上 | 用 `latexmk` 自动处理多遍 |
| `Overfull \hbox` | 内容超出行宽（不是编译错误） | 调整文本、`\raggedright`、`\resizebox`、表格用 `tabularx` |
| `Underfull \hbox` | 断行不理想（通常可忽略） | 调整措辞或 `\sloppy`（谨慎） |
| `Missing character: There is no ... in font` | 当前字体缺该字形 | 换字体（`fontset=fandol` 或指定支持中文的字体） |
| `Font ... not found` / `fontspec error` | 字体名错误；字体未安装 | 用系统字体名；Windows 用 `fc-list`/字体设置；或改 `fontset=fandol` |
| `Emergency stop` | 前面有更严重的错误 | 往上找第一个 `!` 或 `file:line:` 错误 |
| `TeX capacity exceeded` | 宏递归；超大表格；内存不足 | 检查递归宏；拆分文档；增大 `save_size` 等（不推荐） |
| `I can't find file '...'` | 主文件/子文件路径错误 | 在正确目录编译；检查 `\input`/`\include` 路径 |
| `! LaTeX Error: Something's wrong--perhaps a missing \item` | 在 `itemize`/`enumerate` 外用 `\item` | 补 `\begin{itemize}` 或删 `\item` |
| `! Package biblatex Error: File ... not found` | `.bib` 文件名或路径不对 | 检查 `\addbibresource{refs.bib}` 与实际文件 |
| `! Package minted Error: You must invoke LaTeX with the -shell-escape flag` | 未开启 shell-escape | `texbuild.py main.tex --shell-escape` |
| `Command \lhead already defined` | `exam` 文档类已定义页眉命令，又加载了 `fancyhdr` | 用 `exam` 的 `\header`/`\footer`，不要加载 `fancyhdr` |
| 选择题选项错位、跑到上一行 | `tasks` 与 `exam` 的列表缩进冲突 | 改用 `exam` 自带的 `oneparchoices` |
| 题号后仍显示 `points` | `\pointname` 是带参数命令 | 写 `\pointname{分}`，不要用 `\renewcommand` |
| 编译成功但 PDF 空白/缺页 | 缓存；`\end{document}` 缺失；`\includeonly` | 清理 aux 后重编；检查文档末尾 |

## 修复循环

1. 运行 `texbuild.py`，只读它给出的第一条错误。
2. 用 `--context` 或编辑器定位行号，改一个地方。
3. 重新编译；不要一次改多处，否则无法判断哪处修复有效。
4. 若错误位置在宏包内部（`.sty`/`.cls`），真正原因通常在调用处或导言区。
5. 连续两次修不好：最小化复现——复制主文件，逐段注释，直到定位触发错误的片段。

## 需要多遍编译的场景

- 交叉引用、目录、页码：至少 2 遍。
- BibTeX：`pdflatex → bibtex → pdflatex → pdflatex`。
- Biber：`xelatex → biber → xelatex → xelatex`。
- `latexmk` 会自动判断，优先用它。

## 清理后仍失败

```bash
python <skill>/scripts/texbuild.py main.tex --clean
```

只删除主文件对应的辅助文件，不会动 `.tex`、`.bib`、图片和 PDF。
