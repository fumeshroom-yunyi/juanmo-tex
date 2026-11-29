<div align="center">

# 卷墨 · JUANMO

**把「出一份高中试卷」变成一条指令的 LaTeX 技能**

复刻原卷 · 按考点命题 · 选项自动排版 · 数学题图自绘 · 答案解析 · 一键归档

[![Website](https://img.shields.io/badge/website-juanmo--tex.netlify.app-A8372A?style=flat-square)](https://juanmo-tex.netlify.app/)
[![Version](https://img.shields.io/badge/version-v1.0002-1A1815?style=flat-square)](CHANGELOG.md)
[![License](https://img.shields.io/badge/license-MIT-2C6656?style=flat-square)](LICENSE)
[![LaTeX](https://img.shields.io/badge/XeLaTeX-TeX%20Live%202024%2B-1A1815?style=flat-square)](https://www.tug.org/texlive/)

### → [juanmo-tex.netlify.app](https://juanmo-tex.netlify.app/)

[展示页](https://juanmo-tex.netlify.app/) · [GitHub Pages 镜像](https://fumeshroom-yunyi.github.io/juanmo-tex/) · [工作手册](skills/tex/SKILL.md) · [已知短板](#已知短板)

</div>

---

## 这是什么

`卷墨` 是一个面向**高中教师**的 LaTeX 技能包：你跟它说"照这张照片复刻一份"或"按这个范围出一套数学卷"，它在你的工作文件夹里建 `.tex`、画题图、编译、自查，最后交一份可以直接印刷的 PDF，并把这套卷子归档进题库。

它不是一套 LaTeX 模板，而是一份**工作手册 + 工具链**：1,100 行的 SKILL.md 写的是"遇到什么情况怎么做"（选项怎么排、图怎么画、答案怎么写、编译报错怎么修），`scripts/` 是编译与预览工具，`templates/` 是五种文档骨架。

## 三条硬规矩，决定它能不能用

| 规矩 | 为什么 |
| --- | --- |
| **代码写进文件，不贴进对话** | 聊天渲染会把 `$...$` 改成 `$$`、把 `\\[5pt]` 啃成 `\$$5pt]`，从对话复制回 `.tex` 必然编译失败 |
| **选项另起一行、顶格、按实际宽度分三档** | 四个一行放不下就两行等分，再放不下每行一个；宏在编译时量宽度，不按字数猜 |
| **图与 `.tex` 同级、裸文件名、三位题号** | `008.png` 就是第 8 题的图；不建 `图/` 子目录，`ls` 一眼看清这份卷用了哪几张图 |

## 能力

- **复刻原卷**：照片/扫描件 → 结构清单（题号×题型×分值×题干×选项×图×答案）→ 量版式 → 逐题录入 → 逐页视觉比对。图号照抄，不重新编号。
- **按考点命题**：8 件事问清（学科/范围/满分时长/题型/难度锚点/图/答题卡/卷型）→ 蓝图 → 命题规划表（每题带难度系数与构造手法）→ 写题。
- **数学卷自绘题图**：函数图象、圆锥曲线、立体几何用 matplotlib + numpy 出 400 dpi 白底 PNG，图宽按最终印刷宽度给，字号锁定五号。**不交"待画图参数单"**，也不许用占位框顶替。
- **答案与解析**：答案另起一页；选择题写"为什么选、其余错在哪"，填空写关键推导，解答写完整过程。复刻卷按原卷评分标准抄全。
- **排版细节**：分值只标到题型层；题图不标图号（同题多图用 (1)(2) 小序号）；化学方程式按有无有机物分流（`→` / `=` / `⇌`）；中文路径下绕开 latexmk 直接用 xelatex 跑两遍。
- **交付即归档**：每道题的代码按科目写进题库 `.tex`，题图按 `数学-1题图.png` 全库累加编号上传。

## 样张：真跑出来的，不是示意图

[![整卷总览](examples/paper-overview.png)](https://juanmo-tex.netlify.app/#paper)

从资料库 466 个数学题块里随机抽 19 题（8 单选 + 3 多选 + 3 填空 + 5 解答），组的一份 7 页 150 分试卷：

| 文件 | 说明 |
| --- | --- |
| [juanmo-sample-paper.pdf](examples/juanmo-sample-paper.pdf) | 整卷成品，含答案与解析、逐题出处表 |
| [juanmo-sample-paper.tex](examples/juanmo-sample-paper.tex) | 源文件，单文件自包含，`xelatex` 跑两遍即可重编 |
| [paper-01](examples/paper-01.png) ~ [paper-07](examples/paper-07.png) | 逐页 PNG（900 宽），网页与分享用 |

题目按「图片题剔除 → 括号与 `$` 配对校验 → 解析完整性 → 近重复三元组去重 → 来源分散」五道过滤后随机抽取；组卷脚本在 `sample-paper/build/`（换随机种子即可重出一套）。

## 公开题库（可直接用）

`data/` 是作者资料库里的题块库，随仓库一起公开：

| 路径 | 内容 |
| --- | --- |
| `data/试卷.tex` | 760 KB 题块库，一题一块；块首注释头写明「科目 #序号 \| 来源卷 \| 原卷第几题 题型 分值」 |
| `data/图/` | 151 张题图，`<科目>-<序号>题图.<ext>`，与题块序号对应 |

| 科目 | 题块数 | 科目 | 题块数 |
| --- | --- | --- | --- |
| 数学 | 468 | 英语 | 24（语篇块） |
| 物理 | 138 | 生物 | 55 |
| 化学 | 107 | **合计** | **792** |

**用法**：把 `data/` 整个拿走，自己建一个 `main.tex`（`\documentclass{exam}` + `\input{data/试卷.tex}` 不行——它只存题块），从里面复制题块到自己的卷子里即可。题图的相对路径是 `图/…`，所以在 `data/` 目录里编译才能直接引用。

**说明**

- 学生姓名已匿名化（`某同学`）；来源卷名保留，方便追溯出处
- 题图统一压到长边 1600px（原图 90 MB → 12.6 MB），print 尺寸下够用；需要原始分辨率请向作者索取
- 有 14 处题图在公开包里缺失，已就地标注 `%% [图缺失，原为 …]`
- 这些卷子来自作者本人命制与复刻，**仅限教学使用**，请勿商用或二次售卖

## 装到本机

```bash
git clone https://github.com/fumeshroom-yunyi/juanmo-tex.git
cp -r juanmo-tex/skills/tex ~/.workbuddy/skills/tex
```

WorkBuddy 会自动加载 `~/.workbuddy/skills/` 下的技能。之后说一句"按人教A版选择性必修一（到椭圆）出一套高二期中数学卷"即可。

依赖：TeX Live 2024+（XeLaTeX、ctex、exam）、Python 3.10+、matplotlib、numpy。

## 部署

**主站（唯一对外地址）：<https://juanmo-tex.netlify.app/>**

| 站点 | 地址 | 说明 |
| --- | --- | --- |
| **Netlify（主站）** | https://juanmo-tex.netlify.app/ | `netlify.toml` 声明无构建、根目录发布；自定义 404 生效；推 `main` 自动部署 |
| GitHub Pages（镜像） | https://fumeshroom-yunyi.github.io/juanmo-tex/ | 推 `main` 自动重建（`.nojekyll` 跳过 Jekyll） |

`canonical`、`og:url`、`og:image` 全部指向 Netlify 主站。若日后换主站，要同步改 `index.html` 头部这几行，否则分享卡片抓不到图。

## 目录

```
skills/tex/
├── SKILL.md              工作手册（1,100+ 行，含 17 条硬规则）
├── references/           cjk / exam / graphics / packages / recipes / troubleshooting
├── scripts/              texbuild.py（编译）· logscan.py（读日志）· pdfpreview.py（转预览图）
└── templates/            exam-zh · exam-en · article-zh · beamer-zh · standalone-tikz · plot-figure
```

## 已知短板

**它出的题，还不够难。**

技能能保证"卷子长得像卷子"，但保证不了"题出得像真题"。三个具体原因：

1. **没有难度基准**：命题规划表里那一列"难度系数"是模型自报的，没有真题得分率做锚，写 0.45 和写 0.75 往往只是措辞差异。
2. **自编题天然偏保守**：没有外部题源约束时，模型倾向出可直接套公式的题——压轴题末问尤其明显，常常停在"求值"而不是"证明存在性/探究参数范围"。
3. **难度结构靠自觉**：蓝图要求基础 ≤30% / 中档 ≈40% / 难题 ≥30%，但缺少生成后的难度校验，实际产出容易滑向"基础 55% / 难题 7%"。

### 怎么补

| 方向 | 做法 | 代价 |
| --- | --- | --- |
| **接外部题源** | 把你的题库（学校题库、组卷平台、历年真题 PDF）作为候选池，按考点+难度检索后再改编成卷 | 需一套检索接口；有登录站点的还要处理会话 |
| **真题改编强制化** | 压轴题必须标注"改编自某年某卷"，不许凭空命题；改编要写清"改了哪一问" | 需要一份可检索的真题库 |
| **难度闭环校验** | 出卷后先做一轮"盲评"：按每题的构造手法反推得分率，与规划表比对，偏差超 0.1 就回改 | 多一轮生成，耗时约 +30% |
| **本校锚点** | 让技能读你上一份卷子的实际得分率，作为下一份卷子的难度基准 | 需要历史成绩数据 |

详细路线见 [展示页的「局限性」一节](https://juanmo-tex.netlify.app/#limits)。

## 边界

- 不做 Typst（`.typ`）；Word/PPT 走对应技能。
- 不擅自装 TeX 发行版或宏包，缺包只报告 `kpsewhich` 结果与安装命令。
- 复刻卷只用于用户有权使用的教学材料，不公开传播。

## 许可

MIT。手册里的排版经验来自实际出卷踩坑，欢迎提 issue 补充你的口径。

<div align="center"><sub>卷墨 · 出卷如水墨，一笔成型</sub></div>
