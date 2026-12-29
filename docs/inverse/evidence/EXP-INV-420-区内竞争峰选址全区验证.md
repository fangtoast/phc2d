---
title: EXP-INV-420 区内竞争峰选址全区验证
summary: 纳入区内峰后十五例全区宽度均改善，正宽仍一例
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-420
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 区内竞争峰选址全区验证
dataset_scope: 419 标记的 15 个起点与 18 个未标记原样，TE B3–B4 全区 MPB
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-420_202612201044
---

# 区内竞争峰选址全区验证

全区 MPB 确认标记原样中 14/15 的第三带峰高出四点峰超过 0.0005，未标记原样中为 0/18。15 组原样和新旧终点均通过数值门槛。相对 [414](EXP-INV-414-受限增料新起点全区复核.md) 的四点联合选址，加入区内竞争峰后 15 例全区宽度指标均提高，均值增加 0.002967，95% 配对区间 [0.001903,0.004218]，通过宽度比较。正宽仍只有 14 号，从 0.000067 增至 0.000743，达到保守新增标准。

在相同 MPB 频谱上，四点宽度平均下降 0.002867，第三带全区峰超出四点峰的差额平均缩小 0.005834，第四带谷的对应差额平均变化为零。两项相抵后解释净增量。15 例第三带超出量均缩小，其中 12 例四点宽度下降。只按四点排序会错看这 12 例的改进方向。

平均增料从 21.2 增至 30.4 像素，且新增了求解点。[432](../../../experiments/research/EXP-INV-432-区内峰选址双向锁量.md) 交换逐步增料日程，区分位置与用量。此处尚不能归因于单独的选址算法或宣称等成本优势。

[逐例](../../../runs/20261220/EXP-INV-420_202612201044/design.csv) · [带边分解](../../../runs/20261220/EXP-INV-420_202612201044/decompose.csv) · [核验](../../../runs/20261220/EXP-INV-420_202612201044/decompose.sha256)

[方案](../../../experiments/research/EXP-INV-420-区内竞争峰选址全区验证.md) · [统计](../../../runs/20261220/EXP-INV-420_202612201044/metrics.json)
