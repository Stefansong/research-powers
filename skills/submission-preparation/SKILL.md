---
name: submission-preparation
description: Use when a manuscript is ready for submission. Triggers on "cover letter"、"投稿信"、"致编辑信"、"投稿系统"、"ScholarOne"、"EditorialManager"、"怎么投稿"、"submission portal".
---

# Submission Preparation

## Overview

投稿准备的完整流程——Cover Letter 写作 + 投稿系统操作指南。Step 1 撰写高质量 Cover Letter 抓住编辑注意力；Step 2 引导完成投稿系统操作，避免因文件格式或元数据错误被退稿。

## When to Use

- `venue-selection` 完成后 → **自动触发**
- 用户要求写 cover letter / 投稿信
- 论文被拒后需要改投另一期刊/会议 → 重写 cover letter
- 用户第一次向某期刊/会议投稿
- 用户问"怎么投稿"、"投稿系统怎么用"

## When NOT to Use

- 论文尚未完成 → 先 `manuscript-writing`
- 目标期刊/会议未确定 → 先 `venue-selection`
- 回复审稿意见 → `revision-response`
- `pre-submission-verification` 未通过 → 先修正问题

## Domain Routing

读取 `.rp-user-profile.json` 的 `domains` 数组（缺失则先问用户，写回 profile）。
本 skill 需要的领域内容：`venue-templates.yaml` 的 `notes` 字段（特殊投稿要求，如 rebuttal 政策、匿名政策、LaTeX 模板等）

- 对每个激活领域 `<d>`，读取 `${CLAUDE_PLUGIN_ROOT}/domains/<d>/venue-templates.yaml` 中已确定目标 venue 对应条目的 `notes` 字段
- **多领域取并集**（例：medical+ai-cs 的稿件要同时满足两个包的规范）
- 领域未覆盖 → 使用本 skill Workflow 中的通用指引，并提示用户可按
  `${CLAUDE_PLUGIN_ROOT}/domains/_schema.md` 贡献新领域包

---

## Step 1: Cover Letter Writing

Cover Letter 是编辑看到的第一样东西。一封好的 Cover Letter 让编辑送审；一封差的 Cover Letter 导致直接 desk reject——即使论文本身很好。

**原则：不超过 1 页。编辑每天看 20+ cover letters，你有 30 秒抓住注意力。**

### Paragraph 1: Hook（为什么这个发现重要）

- 一句话点明研究解决的问题
- 连接到 clinical/public health significance
- **禁止**以 "Dear Editor, we are pleased to submit..." 开头（太老套）
- **推荐**以研究发现的核心 claim 开头

> ✅ "Early AI-assisted detection of pancreatic cancer on CT could reduce stage IV diagnosis by 30%—yet no validated model exists for routine screening."
>
> ❌ "We are pleased to submit our manuscript entitled '...' for your consideration."

### Paragraph 2: Novelty（比现有研究好在哪）

- 明确说明与最相关的 2-3 篇已发表研究的区别
- 用具体数据/方法差异，不用"comprehensive"、"novel"等空洞词
- **模板：** "Unlike [Author et al., Year] who [方法/局限], we [改进点], achieving [具体结果]."

### Paragraph 3: Journal Fit（为什么投这个期刊/会议）

- 引用该期刊/会议近期发表或收录的 1-2 篇相关文章
- 说明本研究如何补充/延伸这些工作
- 说明目标读者群为什么需要这个研究
- **禁止**只说"your journal is prestigious"（编辑知道，不需要你说）

### Paragraph 4: Declarations（必要声明）

- 论文未在其他期刊/会议审稿中（mandatory）
- 所有作者已审阅并同意投稿（mandatory）
- 利益冲突声明（如有）
- 临床试验注册号（如适用）
- 建议审稿人 2-3 位（如期刊/会议要求）
- 排除审稿人（如有利益冲突）

### 期刊/会议风格适配 + 模板

不同期刊/会议的 Cover Letter 期望不同（强调 impact / clinical relevance / 领域 gap /
方法创新 / rigor）。完整的**期刊风格对照表**和**4 段 `cover-letter.md` 模板**见
`${CLAUDE_PLUGIN_ROOT}/skills/submission-preparation/references/cover-letter-template.md`。

### 改投适配（Cascade Rewrite）

本 skill 是全插件 cover-letter / cascade-rewrite 机制的 **OWNER**。被期刊 A 拒稿后改投
期刊 B 时，核心原则：**不要只改期刊名重投**——重写 Paragraph 1（hook 角度）和 Paragraph 3
（journal fit），并视情况在 Paragraph 2 提及已据同行评审改进。完整的重写步骤和改投对比表模板见
`${CLAUDE_PLUGIN_ROOT}/skills/submission-preparation/references/cover-letter-template.md`。

（注：`revision-response` 只决定"是否改投"；一旦决定改投，重写机制由本 skill 负责。）

---

## Step 2: Submission System Guide

投稿系统操作错误是被退稿的常见原因之一。文件格式不对、元数据填错、漏传 supplementary 都会导致系统自动退回。

判断逻辑（reasoning）保留在此；所有静态查表见 `${CLAUDE_PLUGIN_ROOT}/skills/submission-preparation/references/submission-systems.yaml`。

### 2.1: 识别投稿系统

按出版商/期刊家族或会议确定投稿系统（ScholarOne / Editorial Manager (Aries) / eJManager / OJS / OpenReview / CMT）。
完整对照表见 `${CLAUDE_PLUGIN_ROOT}/skills/submission-preparation/references/submission-systems.yaml`（`submission_systems`）。
注意：PLOS 系列使用 **Editorial Manager (Aries)**，旧版 Bench>Press 已停用；ML/AI 会议常用 OpenReview 或 CMT（见 2.6/2.7）。

### 2.2: 文件准备

必传文件（manuscript / cover letter / figures / tables / title page）+ 可能需要的文件
（supplementary / reporting checklist / COI / 伦理批准 / 数据可用性声明 / CRediT）。
完整清单和命名规范见 `${CLAUDE_PLUGIN_ROOT}/skills/submission-preparation/references/submission-systems.yaml`（`file_preparation`）。

### 2.3: 元数据填写

投稿系统要求填写 article type、title、abstract、keywords、author list、ORCID、funding、
COI、suggested/excluded reviewers、trial registration 等。**article type 选错会被直接退**，
**title 必须与正文完全一致**。完整字段及注意事项见 `${CLAUDE_PLUGIN_ROOT}/skills/submission-preparation/references/submission-systems.yaml`
（`metadata_fields`）。

### 2.4: 上传与提交

按 manuscript → figures → tables → supplementary → cover letter 顺序上传。**提交前必须检查
系统生成的合并 PDF**（图表嵌入、公式、页码、作者信息）。提交后保存 manuscript ID。
完整步骤见 `${CLAUDE_PLUGIN_ROOT}/skills/submission-preparation/references/submission-systems.yaml`（`upload_and_submit`）。

### 2.5: 提交后跟踪

状态含义（Submitted / With Editor / Under Review / Decision Made / Revise）及预计时间见
`${CLAUDE_PLUGIN_ROOT}/skills/submission-preparation/references/submission-systems.yaml`（`post_submission_status`）。**正常审稿周期 4-12 周，
超过 12 周可发礼貌催稿邮件。**

### 2.6: OpenReview（rebuttal 期规则 + 匿名政策）

OpenReview 常用于 ML/AI 会议投稿（NeurIPS / ICLR / TMLR 等），核心是作者-审稿人双盲，且部分会议评审记录最终公开可见。**匿名政策**：提交前检查稿件正文、补充材料、代码仓库是否已去除作者信息、机构名称、致谢和可识别的项目/仓库链接。**Rebuttal 期规则**：每篇论文有固定的 rebuttal 窗口期（通常 1-2 周），对每位审稿人的意见逐条回复；部分会议允许在窗口期内上传修订版 PDF，部分不允许（须核对当届 CFP）。Rebuttal 结束后进入 reviewer-AC 讨论阶段，作者通常不能再发言，除非 AC 主动征询。完整字段和操作步骤见 `${CLAUDE_PLUGIN_ROOT}/skills/submission-preparation/references/submission-systems.yaml`（`openreview`）。

### 2.7: CMT（Microsoft Conference Management Toolkit）

CMT 常用于 CV/AI 会议投稿（CVPR / ICCV / ECCV / AAAI 等）：提交时需选择 Track/Subject Area（决定分配的审稿人池）；supplementary material 通常与正文分开上传，且有独立大小限制；Author Response（rebuttal）窗口字数/页数有严格限制（常见 1 页 PDF 或限字数文本框）。完整字段和操作步骤见 `${CLAUDE_PLUGIN_ROOT}/skills/submission-preparation/references/submission-systems.yaml`（`cmt`）。

---

## Common Mistakes

| 想法 | 现实 |
|------|------|
| "Cover letter 就是走个形式" | 高 IF 期刊的 desk reject 有 40%+ 在编辑看完 cover letter 后决定 |
| "越详细越好" | 超过 1 页 = 编辑不看。简洁是尊重 |
| "附上全部摘要" | 编辑会看论文本身，cover letter 不要复制粘贴 |
| "说 'novel' 就够了" | 没有具体比较的 'novel' 是空话 |
| "不需要提审稿人建议" | 好的审稿人建议帮编辑省时间，增加好感 |
| "被拒后原封不动投下一个" | 编辑可能是同一圈子的人，会看出来 |
| "PDF 预览不看也行" | 图表错位/公式乱码 = desk reject |
| "Suggested reviewers 随便填" | 好的建议能加速审稿 |
| "COI 声明写 None 就行" | 虚假 COI 声明 = 学术不端 |
| "文件大小没关系" | 某些系统限制 10MB，超大文件需压缩 |
| "投完不管了" | 跟踪状态，超时催稿 |
| "OpenReview/CMT 代码仓库先放着，录用了再匿名化" | 双盲审稿要求提交时即匿名，事后补匿名化 = 违规，可能被直接拒稿 |
| "会议 rebuttal 想写多长写多长" | OpenReview/CMT 的 Author Response 通常有严格字数/页数限制，超出部分不计入审阅 |

## Output

| 文件 | 内容 | 来源 |
|------|------|------|
| `cover-letter.md` | 4 段 Cover Letter（Hook / Novelty / Journal Fit / Declarations） | Step 1，模板见 `${CLAUDE_PLUGIN_ROOT}/skills/submission-preparation/references/cover-letter-template.md` |
| 改投对比表（嵌入 cover-letter.md 或单独） | 期刊 A vs B 的 hook 角度、引用文章、修改原因 | Cascade Rewrite，模板见 `${CLAUDE_PLUGIN_ROOT}/skills/submission-preparation/references/cover-letter-template.md` |
| 投稿操作记录 | 投稿系统、已传文件清单、metadata、manuscript ID（含 OpenReview/CMT 时另记 anonymity 检查结果、rebuttal 窗口截止时间） | Step 2 |

## Red Flags — STOP

- Cover letter 超过 1 页 → 精简
- 没有提及目标期刊/会议的任何特征 → 补充 Journal Fit
- "Dear Sir/Madam" → 查找编辑姓名（如果能确认）
- 声称论文"首次"/"唯一"但无依据 → 验证或删除
- 抄袭/原封不动复用另一篇论文（或前一期刊）的 cover letter → 重写
- 虚假 COI 声明 → 学术不端，必须如实填写
- 未检查系统生成的合并 PDF 就点 Submit → 图表错位/公式乱码 = desk reject
- OpenReview/CMT 提交材料（含代码仓库）未匿名化 → STOP，先完成匿名化再提交
- `pre-submission-verification` 未通过就投稿 → STOP，先修正问题

## Convergence

当以下条件全部满足时完成：
1. Cover Letter 4 段结构完整（Step 1）
2. Hook 有具体的核心 claim（不是空泛描述）
3. Novelty 有与具体文献的比较
4. Journal Fit 引用了目标期刊/会议的近期文章/论文
5. 所有必要声明已包含
6. Cover Letter 总长度不超过 1 页（约 350-450 words）
7. 所有必传文件已准备且格式正确（Step 2）
8. 元数据已完整填写（Step 2）
9. PDF 预览已检查无误（Step 2）；如为 OpenReview/CMT，匿名化检查已通过
10. 用户已完成提交或知道如何操作

## 衔接规则

### 强制衔接（不可跳过）
- 如果 `pre-submission-verification` 未通过 → 阻止生成 cover letter / 投稿，先修正问题
- 投稿成功后收到审稿意见 → `revision-response`

### 前置依赖（不满足则阻止）
- **必须**有完成的论文（`manuscript-writing`）
- **必须**有确定的目标期刊/会议（`venue-selection`）
- **必须**有 `pre-submission-verification` 全部通过

### 可选衔接
- `venue-selection` 完成后 → 自动触发本 skill
- 论文被拒后需要改投 → 由 `revision-response` 做改投决策后触发本 skill 重写 cover letter
