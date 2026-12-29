---
title: EXP-INV-381 等面积调频与换位兼容性
summary: 九组联合设计没有同时满足两项目标，新边界 48 对时的两点频差接近零。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-381
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 等面积调频与换位兼容性
dataset_scope: 338 的 SS，原差异区三档和新边界六档，五点 MPB
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-381_202612200753
---

# 等面积调频与换位兼容性

加权选址的两个目标是提高 B4 在 M 和 Q 的频差 D，以及让 X 点 B3 低于 0.44。对每个权重，按一阶响应挑选增减位置，可以求得该加权和的最大值。两个目标的较小值不超过任何一组加权均值。五点裕量也不超过目标减去 X 点 B3。因此各权重最大值中最小者给出原场近似下兼容性分数的上界。九组上界均负，不约束真实物理结果。

| 新边界各 32 像素 | D | 五点裕量 |
|---|---:|---:|
| 压低 X 点 B3 | −0.005792 | 0.000946 |
| 提高两点频差 | 0.002346 | −0.004702 |
| 联合选址 | −0.000059 | 0.000157 |

主例的较小值提高，仍未同时为正。联合选址在原差异区 32 对、新边界 32、48、64 对覆盖目标。新边界 48 对的 D 为 −0.00000319，裕量 0.000329，原场上界为 −0.000128。实际分数超过近似上界，需检验更新场后的响应与分辨率敏感性。接续 [382](../../../experiments/research/EXP-INV-382-竞争临界点场更新.md)。

作业 8839823 用 12 核 57 秒。WSL 核验旧端点、方案摘要及五点结果。[逐例](../../../runs/20261220/EXP-INV-381_202612200753/details.csv) · [核验](../../../runs/20261220/EXP-INV-381_202612200753/verified.sha256)

[方案](../../../experiments/research/EXP-INV-381-等面积调频与换位兼容性.md) · [统计](../../../runs/20261220/EXP-INV-381_202612200753/metrics.json)
