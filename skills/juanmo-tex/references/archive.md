# 归档到本地资料库与同步 GitHub（R16 / R20 / R21 / R22 / R25 / R26）

每次出完卷、复刻完卷，收尾都要归档；**第一站固定是本地资料库 `D:\latex\juanmo-tex\data`**，
累计满 100 题才推 GitHub。不再写 WorkBuddy 云资料库。

## 1 归档目标（唯一录入地）

| 本地路径 | 说明 |
| --- | --- |
| `D:\latex\juanmo-tex\data\试卷.tex` | 题库归档文件；数学 → 物理 → 化学 → 英语 → 生物分区，一题一块 |
| `D:\latex\juanmo-tex\data\图\` | 题图仓库；`<科目>-<序号>题图.<ext>`，与 `试卷.tex` 同级 |

- 这就是本地仓库 `D:\latex\juanmo-tex` 的 `data/` 目录，也是公开仓库 `fumeshroom-yunyi/juanmo-tex`
  的 `data/` 对应内容——**录入即落在待推送位置**，不再有「云端资料库 → 本地仓库」的二次搬运。
- 上次成功推送的锚点（v1.0028，2026-12-23）：3446 题块（数学 2792 / 物理 402 / 化学 128 /
  英语 69 / 生物 55），571 张题图。本地 `data` 允许领先于远端，待同步数 = 本地块数 − 3446；
  2026-12-24 实测本地 3484 块 / 572 图，距上次同步累计 38 题、还差 62 题。
- 直接读写本地文件即可（不调用任何云资料库 API、不加载 `library` 技能）。写入前先备份或确认可回滚，
  避免把已有题块改坏。

## 2 六步固定顺序

1. **抽题块**：逐题把「题干 + 选项 + 图 + 答案 + 解析」抄成一块，块首一行注释头：
   `% ---- 数学 #2793 | 2026-12-24 某某卷（新出卷）| 原卷第 3 题 单选 5 分 | 椭圆离心率 ----`
   **注释头里不得出现学生姓名与品牌字样**（姓名一律写「某同学」，学校名、联考名保留）。
2. **定序号**：读 `D:\latex\juanmo-tex\data\试卷.tex` 现有内容，数出**该科目分区已有的最大序号 N**，
   本次第一块从 **N+1** 起、逐题 +1。**序号全库累加，不是原卷题号**（原卷题号只写在注释头里）；
   某科目第一次归档从 1 起。
3. **写图**：按 R24 把工作文件夹里的题图**都写进** `D:\latex\juanmo-tex\data\图\`
   （Python/sculta 自绘 PNG 或按分流截取的原图等，保留原扩展名；TikZ 内联化学流程图按对应 `.tex` 代码归档，另存一份 PNG 备查），
   命名 `<科目>-<序号>题图.<ext>`，序号与题块一一对应；一题多图写 `数学-12题图a.png`、
   `数学-12题图b.png`（共用序号）。**录入时即按推送口径处理**：长边压到 1600px
   （JPEG `quality=85, progressive`；PNG `optimize`，压完仍 >600 KB 转 128 色调色板）；
   原始分辨率图仍留在出卷工作文件夹，不覆盖、不删。历史归档里已有的 `.jpg` 等扩展名保留原样不动。
   归档后的题图就是题库资产：下次新出卷选到这道题时，可直接把该图复制进工作文件夹沿用（R24）。
4. **追加代码**：按科目插到 `data\试卷.tex` 对应分区的**末尾**（下一个分区标题之前），分区不存在就新建；
   顺序固定 **数学 → 物理 → 化学 → 英语 → 生物**。原有内容一律保留，不重排、不改写、不删。
5. **本地核验**：保存后回读确认——新增块数、各科最大序号、题图文件名与块内插图路径一一对应、
   注释头无学生姓名与品牌词（`grep -c '三陶'` 必须为 0）、`试卷.tex` 可正常读取。
6. **算待同步数**：`本地 data/试卷.tex 块数 − 上次成功推送 GitHub 的块数` =
   **距上次推送累计新增的题数**（跨轮累加，不按本轮录了几题、也不因本轮不满 100 就清零）。
   **不足 100 只留在本地 `data`**，交付时报「本次归档 N 题，距上次同步已累计 M 题，还差 100−M 题」；
   **满 100 才按 §6 同步**（用户当次明说“现在就同步”则直接走）。

## 3 归档副本的三条硬性口径

- **`试卷.tex` 是题库，不是可编译整卷**：不写 `\documentclass`、`\begin{document}`、宏包、`choiceblock`
  宏定义，只存题块；能编译的整卷只留在工作文件夹。
- **插图路径写 `图/<科目>-<序号>题图.<ext>`**：如 `\includegraphics[width=6.4cm]{图/数学-12题图.png}`，
  与 `data\图\` 同级、直接对应本地文件；工作文件夹的原 `.tex` 保持不动，仍写裸文件名 `012.png`。
  两边互不影响。
- **答案与解析逐行 `%` 注释**：`% 【答案】B`、`% 【解析】……`，粘回卷子时不会漏到题目页；
  题干、选项宏、图照原样保留。解析里的 `$...$` 原样抄，不要改成 `$$`。

标准骨架（首次归档写一次；现有 `data\试卷.tex` 已有内容，只按分区追加）：

```latex
% ============================================================
%  试卷题库 · 本地资料库（D:\latex\juanmo-tex\data）
%  分区顺序：数学 → 物理 → 化学 → 英语 → 生物
%  一题一块，块首注释头：
%    % ---- 科目 #序号 | 来源卷与日期 | 原卷第几题 题型 分值 | 考点 ----
%  题图：同级「图」文件夹，<科目>-<序号>题图.png，序号全库累加
%  说明：本文件是题库，不是可编译整卷；答案与解析以 % 注释保存
%  说明：推送前须零品牌词、学生姓名已替换成「某同学」
% ============================================================

%%%%%%%%%%%%%% 数学 %%%%%%%%%%%%%%

% ---- 数学 #1 | 2026-11-13 宿城一中高二期中（新出卷）| 原卷第 1 题 单选 5 分 | 集合运算 ----
\question 已知集合 $A=\{1,2,3\}$，$B=\{2,3,4\}$，则 $A\cap B=$
\begin{choiceblock}
  \citem{$\{1\}$}
  \citem{$\{2,3\}$}
  \citem{$\{1,4\}$}
  \citem{$\{1,2,3,4\}$}
\end{choiceblock}
% 【答案】B
% 【解析】交集取公共元素，$A\cap B=\{2,3\}$；A 少了 3，C、D 混入非公共元素。

%%%%%%%%%%%%%% 物理 %%%%%%%%%%%%%%

%%%%%%%%%%%%%% 化学 %%%%%%%%%%%%%%

%%%%%%%%%%%%%% 英语 %%%%%%%%%%%%%%

%%%%%%%%%%%%%% 生物 %%%%%%%%%%%%%%
```

## 4 英语按语篇计题（R22）

英语分区**只收非听力题**，且**按语篇计题**：

- **剔除听力**：听力试题、原文、音频转写一律不归档；入库前整段去掉。
- **一篇一块**：一篇阅读 = 1 个题块（哪怕 3—5 小题）、一篇完形 = 1 块（哪怕 15 空）、
  一篇七选五 = 1 块、一篇读后续写 = 1 块、一篇作文 = 1 块；同属语篇的语法填空按一篇 1 道。
  **不要**把阅读的每个小题、完形的每个空单独切块。
- **块内保留全篇**：题干照抄语篇原文与全部小题（阅读保留 A—D 选项，七选五保留 A—G，完形保留
  (1)—(15) 与四选一）；答案写成一到多行 `%` 注释（`% 【答案】1. B 2. C …`）；解析按小题逐条写
  （阅读写到“定位句 + 选项对错”，完形写“上下文线索 + 词义辨析”）。
- **序号**：一个语篇占一个序号，仍全库累加；4 篇阅读 + 七选五 + 完形 + 语法填空 + 续写 + 作文
  = 连续 9 个序号。语篇配图按该块序号命名 `英语-<序号>题图.png`。
- 只管归档口径，不改排版：完形、七选五仍按 exam.md 的 `\clozerow` / A—G 每行一个。

## 5 一次归档多份卷（整目录整理进题库）

1. **先出清单再动手**：`find <目录> -name "*.tex"`，按路径判科目，排除非试卷（`作业/`、`错题本`、
   `知识点`、`答题纸`、`技巧`），清单先给用户过一眼。
2. **写抽题脚本放该目录的 `build/`**，不要手抄：题目标记各家不同（`\question`、`\item`、
   `\noindent\textbf{N.}`、`\qnum{N}`、`\quest{N}{}`、裸 `N.`），按出现次数多的那种切；
   **`\item` 只取 enumerate 外层（深度 ≤1）**，否则小问会被当成独立题目。
3. **答案按形态匹配**：`\item \ans{X}`、`\item 答案：X`、`\item X\\`、`\ans{1}{C}`、`\ans{1．B}`、
   `\ak{1．B}{…}`、`\textbf{N. 答案}`、`【答案】` 串、`1. 答案D` 速查列表。匹配不到的宁可写
   「原卷有答案页，本题未自动抽取（见原卷）」，也不要谎称原卷没答案。
4. **选项归一化**：`\optsX{a}{b}{c}{d}`、`\choices{}{}{}{}`、`options/choices` 环境 →
   `choiceblock`+`\citem`；`\optone/\optplain/\optpair` 逐条转 `\citem`。`tabularx` 选项表保持原样。
5. **组装 + 写本地**：题块按科目拼成一个 `试卷.tex` 追加进 `D:\latex\juanmo-tex\data\试卷.tex`；
   题图按 `科目-序号题图` 命名、压到长边 1600px 后复制到 `D:\latex\juanmo-tex\data\图\`。
   不再调用任何上传脚本。
6. **收尾**：删掉 `build/图/` 副本（原图已在本地 `data\图\` 与出卷工作文件夹），
   抽题脚本与 `report.txt` 留着，下次增量跑。

## 6 同步公开 GitHub（R20 / R21 / R25 / R26）

**前提（R26）**：`D:\latex\juanmo-tex` 就是唯一题库与更新源，录入已经直接落在 `data/` 里。
**推送前禁止用 GitHub 远端覆盖本地 `data/`**（那会抹掉未推送的新题）；只做远端对齐检查：
用 GitHub API 查 `main` 最新 commit，确认远端没有需要合并的新提交；若远端有外部新提交，
先合并远端变更并保留本地新增题块，再推。

**门槛（R21）**：**以上一次成功推送为起点累计**，不看单轮录了多少题。
待同步题数 = `D:\latex\juanmo-tex\data\试卷.tex` 当前块数 − 上次成功推送的块数：

```bash
# 本地资料库当前块数（唯一录入地）
grep -cE '^% ---- (数学|物理|化学|英语|生物) #[0-9]+' /d/latex/juanmo-tex/data/试卷.tex
# 上次推送的块数 = 本地 CHANGELOG.md 最新一条「题块总数 X → Y」的 Y
grep -m1 -E '题块总数' /d/latex/juanmo-tex/CHANGELOG.md
```

两个数之差就是「距上次推送已累计新增题数」，**跨轮累加、任何一轮结束都不清零**：
一轮 74 题不满 100 就先只留本地 `data`，下一轮再录 30 题、累计 104 题就推。
待同步 **< 100** 交付时明说「本次归档 N 题，距上次同步已累计 M 题、还差 100−M 题」；
**≥ 100** 才走下面的全流程。超过 200 题主动提醒用户该同步了。
（“本轮/本次只录了几题”不是判断依据；只有用户当次明说“现在就同步”才跳过门槛。）

**例外（只有一条）**：用户当次明说“现在就同步 / 推到 GitHub”。

**勘误类改动不单独推**——答案写错、题块结构坏、编码乱码、图片与题号错位，都只把本地 `data` 改对、
在交付里点名改了哪几个块，**跟下一批累计满 100 时一起推**。理由：题目没新增，单推只涨版本号不涨题量，
还会把 “100 题一批” 的批次节奏打散。除非用户当次明说现在推。

### 6.0 核对「上次推送的块数」

优先读本地 `D:\latex\juanmo-tex\CHANGELOG.md` 最新一条「题块总数 X → Y」的 Y（本地仓库与远端同步时即为准）；
需要确认远端没有被别人更新时，用 Git Data API 只读元数据 + 远端 `CHANGELOG.md`，**不下载 1.5 MB 全文**
（慢网下半截文件不许拿来计数）：

```bash
API=https://api.github.com/repos/fumeshroom-yunyi/juanmo-tex
# ① 文件树（几 KB）：拿到远端最新 commit / 文件 blob sha
curl -sS --ssl-no-revoke -H "Accept: application/vnd.github+json" \
  "$API/git/trees/main?recursive=1" \
  | python -c "import sys,json;[print(t['path'],t['sha'],t.get('size')) for t in json.load(sys.stdin)['tree'] if t['path'] in ('data/试卷.tex','CHANGELOG.md','VERSION')]"
# ② 取远端 CHANGELOG.md（6—8 KB）：最新一条「题块总数 X → Y」的 Y 即上次推送块数
curl -sS --ssl-no-revoke "$API/git/blobs/<CHANGELOG.md 的 sha>" \
  | python -c "import sys,json,base64;print(base64.b64decode(json.load(sys.stdin)['content']).decode())" \
  | grep -nE "题块总数|## v"
```

Windows Git Bash 的 curl 必须加 `--ssl-no-revoke`（否则报 `CRYPT_E_NO_REVOCATION_CHECK`）；
`~/.workbuddy/juanmo-sync` 是废弃空壳，别当基准。`VERSION` 与 CHANGELOG 首条对不上时，
才回到整份 blob 精确计数（`$API/git/blobs/<sha>` 取全文再 `grep -c`）。**只有真要推送时才下载全文**。

同步步骤：

1. **目标**：仓库 `fumeshroom-yunyi/juanmo-tex`（Public），本地 `D:\latex\juanmo-tex\data\试卷.tex`
   与 `data\图\` 直接对应远端 `data/试卷.tex` 与 `data/图/`。**不要再另建工作副本**。
2. **远端对齐**：先查远端 `main` 最新 commit；只有本仓库自己推过（无外部新提交）才直接往下走，
   否则先合并远端差异、保留本地新增题块。**严禁 `git checkout`/`git pull` 覆盖未推送的 `data/`**。
3. **图片与脱敏复核**：录入时已压到长边 1600px、注释头已替换学生姓名为「某同学」；推送前复核
   `grep -c '三陶'` 为 0、无真实学生姓名、仅处理本批新增图不重压旧图（原始分辨率图留在出卷工作文件夹）。
4. **更新 README 题块数表（满 100 题同步时必做）**：公开仓库 `README.md` 的题块数统计表逐科改到本批最新块数，
   与本地 `data\试卷.tex` 逐科实数一致（用 `grep -cE '^% ---- <科> #[0-9]+'` 现数，不靠估算）：
   数学、物理、化学、英语（语篇块，写法 `英语 | 33（语篇块）`）、生物、**合计**（合计=各科之和，改完回算一遍）。
   表头保持 `| 科目 | 题块数 | 科目 | 题块数 |`，五行顺序 数学/英语、物理/生物、化学/合计；同页提到的
   题图张数、`data/试卷.tex` 大小等数字如与实际不符也一并改对。README 与题库同一次提交推送。
5. **凭据**：token 从环境变量 `JUANMO_GH_TOKEN` 或 `~/.workbuddy/.juanmo-gh.json`
   （`{"token":"github_pat_..."}`）读取；**缺失就停下来问用户要**，不要猜、不要翻历史对话找。
   token 只出现在请求头或命令行参数里，不写进仓库、不写进 `data/`、不写进工作文件夹、不在回复里复述。
6. **推送**：在 `D:\latex\juanmo-tex` 操作；沙箱代理会拦 git 的证书吊销检查，必须带 `GIT_SSL_NO_VERIFY=true`：

   ```bash
   cd /d/latex/juanmo-tex
   git add -A && git commit -m "题库同步 $(date +%F)：新增 <科目> #<起>-<止>"
   GIT_SSL_NO_VERIFY=true git push "https://x-access-token:$TOKEN@github.com/fumeshroom-yunyi/juanmo-tex.git" main:main
   ```

   走 GitHub REST API 直连也可以（contents API 逐文件提交变更 blob），但不要走 tarball/codeload。
7. **核验**（不能只看 push 的 `main -> main`）：`raw.githubusercontent.com/.../data/试卷.tex` 返回 200
   且字节数对得上；抽一张新图也 200；`raw.githubusercontent.com/.../README.md` 里题块数表各科与合计
   等于本批实数。任何一项不对重试一次，仍失败按 11 报告。
8. **版本跟批次走**：每批同步把 `VERSION` 四位小数 +1（`1.0028` → `1.0029`），`CHANGELOG.md` 记一条
   （本批新增题号、题块总数变化、README 题块数表已更新），`git tag -f v1.0029` 并推 tag。
   批与批之间（只写本地 `data`）不升版本、不改 README。
9. **同步发 Release（R25，每满 100 题推送的批次必做）**：push 并核验通过后，用第 8 步同一个 tag 发一个
   GitHub Release，与批次一一对应（不补发历史、不额外多发；只写本地 `data` 的批次不发也不升版本）。
   - `tag_name` = 已推的 `v1.0029`；`name` = `v1.0029：题库同步 2026-12-24（新增 N 题）`；`draft:false`、`prerelease:false`。
   - 正文（Markdown）至少含：本批日期、分科新增题号区间、题块总数 X → Y、各科题块数（与 README 表实数一致）、
     `data/试卷.tex` 链接；底稿取 `CHANGELOG.md` 新增那条。
   - 中文正文先写成 UTF-8 的 `release.json` 再 `--data-binary`，别在命令行里拼中文；token 只放请求头：

```bash
API=https://api.github.com/repos/fumeshroom-yunyi/juanmo-tex
TOKEN="${JUANMO_GH_TOKEN:-$(python -c "import json,os;print(json.load(open(os.path.expanduser('~/.workbuddy/.juanmo-gh.json')))['token'])")}"
python - <<'PY'
import json
json.dump({"tag_name":"v1.0029","name":"v1.0029：题库同步 2026-12-24（新增 N 题）",
           "body":"## 本次同步\n- 日期：2026-12-24\n- 新增：数学 #2793—#2802 …\n- 题块总数：3446 → 3546\n"
                  "- 各科块数：数学 X / 物理 X / 化学 X / 英语 X（语篇块）/ 生物 X\n"
                  "- [data/试卷.tex](https://github.com/fumeshroom-yunyi/juanmo-tex/blob/main/data/%E8%AF%95%E5%8D%B7.tex)",
           "draft": False, "prerelease": False},
          open("release.json","w",encoding="utf-8"), ensure_ascii=False)
PY
curl -sS --ssl-no-revoke -X POST -H "Authorization: Bearer $TOKEN" \
  -H "Accept: application/vnd.github+json" -H "Content-Type: application/json" \
  --data-binary @release.json "$API/releases"
# 核验：tag_name 等于本批 VERSION、draft=false
curl -sS --ssl-no-revoke "$API/releases/latest" \
  | python -c "import sys,json;r=json.load(sys.stdin);print(r['tag_name'],r['name'],r['draft'],r['html_url'])"
```

   - 同 tag 的 Release 已存在（`422 already_exists`）时改为 `PATCH $API/releases/tags/v1.0029` 更新正文，
     不重复创建、不换 tag；`release.json` 用完即删，不进仓库、不进 `data/`、不进工作文件夹。
10. **失败要说**：对齐 / 压缩 / 脱敏 / 推送 / 核验 / Release，卡在哪一步就明说哪一步并附错误首行；
   **不许静默跳过、不许谎报“已同步”**，也不许只推 tag 不建 Release。常见原因按序查：token 过期（401）、
   无 Contents 权限（403）、沙箱证书（补 `GIT_SSL_NO_VERIFY`）、远端有新提交（先合并再推，别覆盖本地 `data/`）。

## 7 收尾要报的事

交付摘要里加一行：**本科目归档序号区间**（如“数学 #2793—#2812”）、**本次写入 local `data\图\` 的图**、
**距上次同步已累计 N 题（还差 100−N 题）**、`D:\latex\juanmo-tex\data\试卷.tex` 的路径；
本次触发了 GitHub 同步的，再加一句「README 题块数表已更新：数学 X / 物理 X / 化学 X / 英语 X / 生物 X，合计 X」，
并给出**本批 Release 的版本号与链接**（如 `v1.0029` + `html_url`，R25）；Release 没发成要明说卡在哪一步。
归档失败（文件读写、编码、脚本报错）**不许静默跳过**，明确说“卷子已交付，但本地资料库归档未完成 + 卡在哪一步”。
只有用户当次明说“这次不用归档”才跳过。
