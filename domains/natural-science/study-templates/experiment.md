# Natural Science — Experimental Study Template

Fill-in skeleton for `experimental`-typology studies in natural-science domains (biology, chemistry,
physics, earth/environmental science — lab or field). Router logic and judgment criteria live in
`skills/study-design/SKILL.md`; this file holds only the fill-in structure, extended with
natural-science-specific control/replication/blinding/reproducibility conventions not covered by
`domains/medical/study-templates/experiment/` (animal-study/qPCR/western-blot protocol specifics) or
`domains/ai-cs/study-templates/` (computational benchmark/simulation design).

## 1. 研究概要
标题、研究问题、假设（可证伪、预先设定，不可在看到结果后调整）

## 2. 实验设计

### 对照设置（Controls）
- **阴性对照**：排除背景/本底信号（如无处理组、空白试剂对照、未接种对照）
- **阳性对照**：验证实验系统本身可检出预期效应（已知有效试剂/条件）
- **载体/溶剂对照**：排除处理介质本身（溶剂、缓冲液、递送载体）的效应
- **环境/程序对照**（野外/现场实验特有）：同址未处理样地、处理前基线测量，用以排除时间趋势与场地异质性混淆
- 按体系需要增加：同型对照（isotype control）、回补/挽救对照（rescue control）、阳性药物对照等

### 重复设计（Replication）
- **独立生物学重复 / 独立批次 / 独立运行** ≥3（写明具体数量及理由；样本量计算方法见 `skills/data-analysis-planning`）
- **技术重复**（同一样本多次测量）须与生物学重复严格区分标注，不得计入统计意义上的 n
- 野外/现场实验：明确"重复"的空间尺度（是否为独立样地/独立个体/独立时间点），避免伪重复（pseudoreplication）

### 盲法（Blinding）
- 分组/施加处理/结局评估三方是否可分离执行；写明可行的盲法层级（单盲/双盲/不可行时的替代措施）
- 不可双盲的体系（如野外生态操作、宏观物理装置）：至少对结局评估者设盲（如物种鉴定、图像判读、光谱/数据分析前先固定分析流程再揭盲分组）
- 随机化方法（简单随机/分层随机/区组随机）及分配隐藏方式须明确记录

### 主要终点 / 测量指标
- 唯一、预先定义的主要结局指标，禁止事后更换（outcome switching）
- 次要指标须与主要指标区分标注

## 3. 材料与方法可复现性（Reproducible Materials & Methods）
- **试剂/材料**：制造商、货号、纯度/等级（如化学试剂 CAS 号、生物材料株系/品系来源）、批号（lot number）
- **仪器设备**：型号、校准记录、关键参数设置（温度、压力、波长、分辨率等）
- **环境/现场条件**（野外实验必填）：采样时间窗口、气象/水文条件、地理坐标（涉及濒危物种或敏感生境须脱敏，见 `ethics.yaml` 的 `biosafety_field`）
- **详细方案存档**：建议将逐步操作方案存入 protocols.io 或等效平台，并在方法学部分引用 DOI，便于第三方逐步复现
- **数据与代码**：原始数据、分析脚本、统计代码应随论文提交或存入公共仓库（见 `reporting-standards/standards-index.yaml` 的 FAIR 原则条目）

## 4. 样本量
方法与出处 → `skills/data-analysis-planning`；预实验/文献来源的效应量估计须写明依据

## 5. 伦理合规
动物/野外采样/生物安全相关审批 → `ethics.yaml`；跨机构/跨境样本共享须核实 CITES 与生物安全等级要求
