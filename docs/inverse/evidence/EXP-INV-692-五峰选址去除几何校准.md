---
title: EXP-INV-692 五峰选址去除几何校准
summary: 未校准时五峰仍优于单峰，局部几何校准的额外收益未通过主比较。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-692
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 五峰选址去除几何校准
dataset_scope: 675 同批 120 个 B3–B4 TE 临界起点，四臂重新选址，192 FEM。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-692_202612210628
---

# 五峰选址去除几何校准

从选址开始去掉几何校准，五峰最小仍比单峰多开 4 组，平均有符号带宽增加 527.27，95% 配对区间 [365.39, 701.39]。下表数值均为校准减未校准，单位为归一化频率百万分之一。

| 选址方法 | 开隙数，未校准 → 校准 | 平均带宽差 | 95% 区间 |
|---|---|---:|---|
| 单峰 | 33 → 32 | −34.37 | [−94.09, 24.86] |
| 五峰平均 | 34 → 33 | +57.76 | [5.99, 110.03] |
| 双峰最小 | 37 → 36 | +15.46 | [−40.65, 70.76] |
| 五峰最小 | 37 → 38 | +31.50 | [−21.23, 86.51] |

主比较中 117 组修改不同，校准后 57 胜 60 负，新开两组、失去一组。平均差区间跨零。五峰平均的次要比较也少开一组。现有证据支持在该分布考虑竞争峰，尚未确认局部校准能稳定改进五峰选址。下一步应比较两种方法的分歧与实际峰谷接替。M9 分配 76.41 核时。

[逐例](../../../runs/20261221/EXP-INV-692_202612210628/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-692_202612210628/verified.sha256)

[方案](../../../experiments/research/EXP-INV-692-五峰选址去除几何校准.md) · [统计](../../../runs/20261221/EXP-INV-692_202612210628/metrics.json)
