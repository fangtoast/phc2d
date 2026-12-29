---
title: EXP-INV-430 七号末步增料量与选址
summary: 七号两条路径的末步增料效果相反，固定路径第七步已双侧越界
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-430
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 七号末步增料量与选址
dataset_scope: 424 七号，两路径各五个结构，183 点双网格 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-430_202612201121
---

# 七号末步增料量与选址

固定邻域路径第七步在 183 点上的第三带最高频率为 0.494776，第四带最低频率为 0.489933，校正后的目标为 0.490512。增料继续降低上带边，单靠增料已无法覆盖目标。原四点路径第七步上带边为 0.498241，仍有下移空间。

128 网格目标裕量如下，单位为归一化频率的百万分之一。两条原始末步均逐像素复现，192 网格四组增量方向和规则排序相同。

| 第七步路径 | 选址依据 | 增加 14 | 增加 36 |
|---|---|---:|---:|
| 原四点 | 下带边 | −2279 | +796 |
| 原四点 | 下减上 | −3182 | −1557 |
| 固定邻域 | 下带边 | −3571 | −7271 |
| 固定邻域 | 下减上 | −1807 | −3285 |

两项同向假设均未通过。原路径按下带边增料 36 后，第三带峰从区内移到 (−0.5,0)，第四带谷移到 (−0.5,−0.5)。在固定路径上，同量同规则也到这两点，但上带边已降至 0.483241。相同极值位置无法单独判断是否覆盖。[431](../../../experiments/research/EXP-INV-431-七号提前保留上带边余量.md) 将干预前移一步。

[逐例频率和位置](../../../runs/20261220/EXP-INV-430_202612201121/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-430_202612201121/verified.sha256)

[方案](../../../experiments/research/EXP-INV-430-七号末步增料量与选址.md) · [统计](../../../runs/20261220/EXP-INV-430_202612201121/metrics.json)
