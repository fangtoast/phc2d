---
title: EXP-INV-589 五峰选址的预留组迁移
summary: 预留组正宽数单峰 18、五峰平均 23、双峰与五峰最小均 25，五峰相对双峰区间跨零。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-589
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 五峰选址的预留组迁移
dataset_scope: 75 个预留起点，四种冻结选址，427 点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-589_202612202310
---

# 五峰选址的预留组迁移

75 个原样均为非正宽。相对单峰，双峰和五峰最小各新增 7 个正宽，未丢失已有正宽，五峰平均新增 5 个。下表为五峰最小减各方法的有符号宽度变化，单位为归一化频率的百万分之一。

| 对照 | 正宽数 | 均值差 | 配对 98.33% 区间 |
|---|---:|---:|---:|
| 单峰 | 18 | 803 | [477,1177] |
| 五峰平均 | 23 | 608 | [425,821] |
| 双峰最小 | 25 | 24 | [−15,70] |

五峰最小改变 36 个单峰方案，平均第三带峰下降 764，第四带谷上升 39。控制竞争峰的收益相对单峰在预留组复现，但未证明五峰优于双峰，整组未通过。591 检查局部形状修正的贡献，593 加密复核全部终点。上述开隙只按 FEM 采样判断。

[逐例](../../../runs/20261220/EXP-INV-589_202612202310/contrast.csv) · [开发组掩膜复现](../../../runs/20261220/EXP-INV-589_202612202310/replay.log) · [核验](../../../runs/20261220/EXP-INV-589_202612202310/verified.sha256)

[方案](../../../experiments/research/EXP-INV-589-五峰选址的预留组迁移.md) · [统计](../../../runs/20261220/EXP-INV-589_202612202310/metrics.json)
