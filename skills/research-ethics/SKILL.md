---
name: research-ethics
description: Use when checking ethical compliance of research involving people, animals, data, or AI systems. Triggers on "伦理"、"IRB"、"知情同意"、"数据隐私"、"数据许可"、"IACUC"、"dual-use"、"AI伦理"、"利益冲突"、"生物安全".
---

# Research Ethics

## Overview

伦理合规贯穿整个研究过程，覆盖五大类：人类受试者、动物、数据隐私与许可、AI 伦理与 dual-use、生物安全/野外。对每一类主动提醒用户检查，但**不强制阻断研究流程**（用户负责确保已获得必要的伦理审批/许可）——除非激活领域包的 `ethics_level: strict`（如 medical），此时涉及人体数据的类别才**要求**给出正式批准号或豁免文号才算完成。

## When to Use

- 涉及人体研究、患者/受试者数据、知情同意
- 涉及动物实验
- 涉及个人数据处理、数据集许可、网络爬取
- 涉及 AI 模型训练/部署，需评估误用风险或披露生成内容
- 涉及野外采样、生物安全等级、社区/文化知情
- `study-design` 或 `manuscript-writing` 阶段自动检查（被动触发）

## When NOT to Use

- 纯计算/模拟研究，不使用任何真实数据集、不涉及人体/动物数据、不训练/部署 AI 模型
- 公开数据集二次分析（**但仍需确认原始数据已获伦理批准，且数据集许可证允许本用途**——见第 3 类，不完全豁免）

## Domain Routing

读取 `.rp-user-profile.json` 的 `domains` 数组（缺失则先问用户，写回 profile）。
本 skill 需要的领域内容：`ethics.yaml`（五类条目的领域细则）+ `manifest.yaml` 的 `ethics_level` 字段（决定严格程度）

- 对每个激活领域 `<d>`，读取 `${CLAUDE_PLUGIN_ROOT}/domains/<d>/ethics.yaml` 与 `${CLAUDE_PLUGIN_ROOT}/domains/<d>/manifest.yaml`
- **多领域取并集**（例：medical+ai-cs 的稿件要同时满足两个包的 `ethics.yaml`——人类受试者 + 模型双用途，见 `using-research-powers` 的多领域示例）
- **多领域的 `ethics_level` 取最严格者**（strict > standard > minimal）——避免因取并集时套用较松的一个而漏检
- 领域未覆盖 → 使用本 skill Workflow 中的通用指引，并提示用户可按
  `${CLAUDE_PLUGIN_ROOT}/domains/_schema.md` 贡献新领域包

## Workflow

对每一类先做**判定**（是否适用），适用则核对**要点**，最终用**声明模板锚点**生成可粘贴进 Methods 的段落。领域细则统一从 `ethics.yaml` 对应键取（键名见下），`ethics_level: strict` 的领域中，任何判定为「适用」的人体相关类别都**要求**给出批准号/豁免文号（缺失记为待办，而非仅提醒）；`standard`/`minimal` 领域缺失项仅作提醒，不阻塞。

### 1. 人类受试者（Human Subjects）

**判定**：涉及患者数据、受试者、访谈、问卷、生物样本 → 适用；纯公开数据集二次分析或纯计算/模拟 → 见 When NOT to Use。

**要点**：
- IRB/伦理委员会批准必要性判定，含豁免情形（公开数据集、匿名问卷通常可豁免，但需说明豁免依据）
- 知情同意（书面/口头/豁免）；弱势群体（儿童、认知障碍者、囚犯等）的额外保护
- 领域细则 → `ethics.yaml` 的 `human_subjects` 键；`ethics_level: strict`（如 medical）时本类适用即**要求**批准号或正式豁免文号

**声明模板锚点**：
> This study was approved by [IRB/EC name] (approval No. [XXX]), or granted exemption because [reason]. [Written/Oral] informed consent was obtained from all participants, or waived because [reason].

### 2. 动物研究（Animal Research）

**判定**：涉及动物实验、细胞系来源动物组织 → 适用。

**要点**：
- IACUC/实验动物伦理委员会批准；3R 原则（Replacement/Reduction/Refinement）落实说明
- 与 `reporting-standards` 的 ARRIVE 报告规范衔接（方法学细节由该 skill 核对）
- 领域细则 → `ethics.yaml` 的 `animal` 键

**声明模板锚点**：
> All animal procedures were approved by the Institutional Animal Care and Use Committee (IACUC) of [institution] (protocol No. [XXX]) and complied with the 3Rs principle.

### 3. 数据隐私与许可（Data Privacy & Licensing）——所有领域适用

**判定**：使用任何含个人信息的数据、第三方数据集、或自行爬取的数据 → 适用（几乎所有研究都会触发本类，不限医学）。

**要点**：
- 个人数据合规意识（GDPR/PIPL 等场景下的处理依据、脱敏方式）
- 数据集许可证与再分发权（CC-BY / CC-BY-NC / 自定义 ToS）是否允许本研究的具体用途（训练/发表/再分发）
- 网络爬取数据的 ToS 与 `robots.txt` 合规性
- 领域细则 → `ethics.yaml` 的 `data_privacy_licensing` 键

**声明模板锚点**：
> Data were used in accordance with the license terms of [dataset/source] (e.g., CC-BY-4.0); no personally identifiable information was retained or disclosed. / Web-scraped data collection complied with the source's Terms of Service and robots.txt.

### 4. AI 伦理与双用途（AI Ethics & Dual-Use）

**判定**：研究训练/微调/部署 AI 模型，或将 AI 用于内容生成/辅助分析 → 适用。

**要点**：
- 模型误用风险陈述（如生成虚假信息、自动化决策偏见）
- 生成内容标识（AI 生成的文本/图像/代码需在方法中披露使用方式，见 `pre-submission-verification` Gate 3 Phase F）
- 受限领域的双用途审查（如生物序列设计、网络攻击工具类模型）
- 作者署名中的 AI 使用披露（写作辅助 ≠ 作者身份）
- 领域细则 → `ethics.yaml` 的 `ai_dual_use` 键

**声明模板锚点**：
> AI-assisted tools ([tool/model name]) were used for [purpose]; all AI-generated content was reviewed and verified by the authors. Potential dual-use risks of [model/method] were assessed and concluded as [conclusion].

### 5. 生物安全与野外作业（Biosafety & Field Work）

**判定**：涉及病原体/受管制生物材料操作，或野外采样/田野调查 → 适用。

**要点**：
- 生物安全等级（BSL）合规
- 采样/野外许可证；跨境样本运输合规
- 文化与社区知情（涉及原住民/地方社区资源或知识时）
- 领域细则 → `ethics.yaml` 的 `biosafety_field` 键

**声明模板锚点**：
> Field sampling was conducted under permit No. [XXX] issued by [authority]; laboratory procedures complied with [BSL level] containment standards.

### 汇总与提醒

逐类标记状态（适用+已满足 / 适用+缺失 / 不适用 N/A），缺失项以**提醒**形式告知用户（`ethics_level: strict` 领域中适用的人体相关类别除外——这类缺失记为待办并在 Convergence 中体现），生成 `ethics-statement.md`（见 Output）。

## Output

生成 `ethics-statement.md`，包含：
- 五类逐条核对状态（适用+已满足 / 适用+缺失 / N/A）及所属 `ethics_level`
- 各类批准号/豁免文号/许可证/许可证编号（如已提供）
- 利益冲突、资金来源、数据/代码可用性声明
- 五类各自可直接粘贴进论文 Methods 的声明段落（已填入真实信息或标注 `[待填]`）
- 缺失项清单，标注为需用户在投稿前补齐的提醒（strict 领域标注为待办）

## Common Mistakes

| 想法 | 现实 |
|------|------|
| "回顾性研究不需要伦理" | 需要伦理审查或正式豁免 |
| "伦理批准号以后再补" | 事后补办多数机构不接受 |
| "数据已经脱敏了没问题" | 仍需确认脱敏方式和法规合规（见第 3 类） |
| "公开数据集想怎么用就怎么用" | 仍需核对许可证是否允许本研究的具体用途（训练/发表/再分发） |
| "AI 生成的内容不用说明" | 需按第 4 类披露 AI 使用方式，否则可能构成学术不端 |
| "野外采样不需要许可" | 跨境/保护区/原住民资源采样通常需要正式许可证 |
| "利益冲突就写'无'" | 必须认真评估并如实声明 |

## Convergence

当以下条件全部满足时完成：
1. 五类均已完成判定（适用/不适用），适用类别的状态已确认（已满足或缺失）
2. `ethics_level: strict` 的领域中，适用的人体相关类别已给出批准号或正式豁免文号（否则视为未完成，列入待办而非仅提醒）
3. 利益冲突、资金来源声明已准备
4. 论文 Methods 中已写入各适用类别的声明段落
5. 缺失项清单已汇总交给用户

## Red Flags — STOP

- 没有伦理批准/许可 → **提醒**用户在投稿前获得批准（`ethics_level: strict` 领域列为待办，其余不阻断流程）
- 数据含可识别患者/受试者信息 → 提醒用户注意隐私保护
- 数据集许可证不允许本研究用途（如 CC-BY-NC 用于商业模型训练）→ 明确提示许可冲突
- 存在明显双用途/误用风险但未评估 → 提醒用户在声明中如实披露
- 禁止编造伦理审查批准信息、许可证名称、采样许可证号——绝不虚构批准号、委员会名称或许可编号

## 衔接规则

### 前置依赖
- 研究涉及五类中任一，或处于 `study-design` / `manuscript-writing` 阶段（被动触发）

### 强制衔接
- 检查结果传入 `pre-submission-verification` 的 **Gate 5**（伦理与合规）
- `study-design` 涉及人体/动物/数据隐私/AI/生物安全 → 自动触发本 skill
- `manuscript-writing` 的 Methods → 自动检查伦理声明是否已写入

### 可选衔接
- 需把伦理声明并入投稿材料 → `submission-preparation`
- 临床试验/系统综述未注册 → 提醒在 `study-design` 阶段先注册（ClinicalTrials.gov / ChiCTR / PROSPERO）
- AI 相关研究需要模型卡/数据集卡 → 提醒在 `data-collection-tools` 或 `manuscript-writing` 阶段附上
