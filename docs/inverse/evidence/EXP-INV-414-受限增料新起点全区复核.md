---
title: EXP-INV-414 受限增料新起点全区复核
summary: 33 个新起点上三法各有三个保守新增，联合对固定峰谷的宽度优势未确认
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-414
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 受限增料新起点全区复核
dataset_scope: 413 全部 33 个同分布新起点，40 像素上限，TE B3–B4 全区 MPB
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-414_202612201026
---

# 受限增料新起点全区复核

124 个不同结构全部通过数值门槛。按起点展开，原样 33 个均未开隙。固定峰谷、自由联合、逐步锁量分别有 5、7、5 个正宽，按两倍误差和筛查后各余 5 个。进一步要求原样也明确负宽，三法均只在 10、19、32 号确认新增。

联合相对固定和锁量的平均宽度增量分别为 282 [−142,714] 和 360 [79,643]，单位为归一化频率的百万分之一，配对 97.5% 区间。仅后一项支持宽度改善，联合判据未通过。

[413](EXP-INV-413-新起点受限增料搜索.md) 四点 FEM 的正宽数为 8、11、11，分别有 3、4、6 项在全区未开隙，无反向漏判。为分离求解器差别，在同份 MPB 频谱上仅看四点则为 8、10、9 项。其中全区失去正宽的 3、3、4 项，单独计入第三带更高峰值均足以消除正宽，单独计入第四带谷值变化均不足。各方法可能共享结构，不能将这些记录视作独立样本。

[开隙判定](../../../runs/20261220/EXP-INV-414_202612201026/design.csv) · [同谱带边分解](../../../runs/20261220/EXP-INV-414_202612201026/replay.csv) · [核验](../../../runs/20261220/EXP-INV-414_202612201026/replay.sha256) · [区内峰对照](../../../experiments/research/EXP-INV-420-区内竞争峰选址全区验证.md)

[方案](../../../experiments/research/EXP-INV-414-受限增料新起点全区复核.md) · [统计](../../../runs/20261220/EXP-INV-414_202612201026/metrics.json)
