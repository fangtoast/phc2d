---
title: EXP-INV-714 生成起点覆盖判定的跨求解器对照
summary: 四点和加密有限元均与历史已判的 376 例中 374 例一致。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-714
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 生成起点覆盖判定的跨求解器对照
dataset_scope: 703 历史 MPB 与 704 同起点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-714_202612210720
---

# 生成起点覆盖判定的跨求解器对照

历史 MPB 有 8 例未决。其余 376 例中，0.49 的 186 例一致。0.44 的 190 例有两处分歧。下表为原始索引和目标裕量，单位为归一化频率的百万分之一。

| 索引 | 历史 MPB | FEM 四点 | FEM 加密 |
|---|---:|---:|---:|
| 31 | +176.49 | −200.01 | −200.01 |
| 57 | −561.30 | +114.68 | +114.68 |

加密没有纠正或引入覆盖错误。目标裕量绝对误差平均减少量为 −0.52，按噪声组重抽的 95% 区间为 [−1.33, 0.00]，单位同表。两处方向相反，不能用总命中数判断逐例一致性。后续设计比较保留全组，临界结果需跨分辨率复算。

[逐例](../../../runs/20261221/EXP-INV-714_202612210720/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-714_202612210720/verified.sha256)

[方案](../../../experiments/research/EXP-INV-714-生成起点覆盖判定的跨求解器对照.md) · [统计](../../../runs/20261221/EXP-INV-714_202612210720/metrics.json)
