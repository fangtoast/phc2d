---
title: EXP-INV-382 竞争临界点场更新
summary: 主例等面积替换后两种场均使五点目标兼容，更新场在三档分辨率的较小分数均更高。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-382
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 竞争临界点场更新
dataset_scope: 请求 8 的四个联合选址结构，三法三档五点 MPB
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-382_202612200756
---

# 竞争临界点场更新

在 [381](EXP-INV-381-等面积调频与换位兼容性.md) 新边界 48 对的结构上，M 与 Q 的第四带频差在三档分辨率中变号。保留增减料总数，只替换一个位置后，冻结场和更新场都让 Q 低于 M，同时覆盖 0.44。以频差和目标裕量的较小值计分，单位为归一化频率的百万分之一。

| 分辨率 | 原样 | 冻结场 | 更新场 |
|---|---:|---:|---:|
| 128 | −3 | 192 | 265 |
| 160 | −12 | 142 | 230 |
| 192 | 42 | 176 | 246 |

四组中原样、冻结场、更新场通过五点兼容判据的组数为 0、2、3。更新场在新边界 32 与 48 对通过优势判据，原差异区 32 对未稳定领先，新边界 64 对三法均未通过兼容判据。四组来自同一请求，不能据此推断新母体收益。频差小于全区复核采用的 0.0005 尺度时须特别检查数值误差。

[全区复核方案](../../../experiments/research/EXP-INV-383-竞争临界点全区复核.md) · [逐组](../../../runs/20261220/EXP-INV-382_202612200756/details.csv) · [核验](../../../runs/20261220/EXP-INV-382_202612200756/verified.sha256)

[方案](../../../experiments/research/EXP-INV-382-竞争临界点场更新.md) · [统计](../../../runs/20261220/EXP-INV-382_202612200756/metrics.json)
