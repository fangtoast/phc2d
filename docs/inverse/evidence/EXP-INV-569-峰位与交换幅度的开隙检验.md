---
title: EXP-INV-569 峰位与交换幅度的开隙检验
summary: 旧候选全部重叠的 73 个起点中，扩大交换后有 10 个出现局部正宽
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-569
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 峰位与交换幅度的开隙检验
dataset_scope: B3–B4 TE，76 个开发起点，三种选址和四档幅度
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-569_202612202201
---

# 峰位与交换幅度的开隙检验

在 73 个起点上，旧的六种双交换均已在已算峰谷间出现带重叠。增加采样只会保持或降低这些带宽上界，单靠重排无法用这六种修改打开带隙。以下为 73 个起点上新候选的七点 FEM 正宽数。

| 选址 | 2 对 | 4 对 | 8 对 | 16 对 |
|---|---:|---:|---:|---:|
| 旧峰自由 | 0 | 1 | 4 | 9 |
| 补峰自由 | 0 | 1 | 3 | 10 |
| 补峰分散 | 0 | 1 | 5 | 8 |

按归一化频率百万分之一计，补峰自由从 2 对增至 16 对的平均带宽增益为 3281.5，配对 98.33% 区间为 2901.8 至 3669.7。16 对时补峰自由比旧峰自由高 395.0（109.7 至 739.6），强制分散比补峰自由低 224.2（−411.6 至 −37.3）。前两项通过局部判据。分散改变了可选位置和场响应，不能归因为接触本身。

全组 912 个候选中有 53 个不同的局部正宽掩膜。局部正宽仍可能被其他峰谷否定，全部进入全区 FEM 和 MPB 复核。

[逐例](../../../runs/20261220/EXP-INV-569_202612202201/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-569_202612202201/verified.sha256)

[方案](../../../experiments/research/EXP-INV-569-峰位与交换幅度的开隙检验.md) · [统计](../../../runs/20261220/EXP-INV-569_202612202201/metrics.json)
