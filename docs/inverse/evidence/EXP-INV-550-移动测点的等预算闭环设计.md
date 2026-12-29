---
title: EXP-INV-550 移动测点的等预算闭环设计
summary: 两起点三策略的终点均为 FEM 正宽。跟踪和固定小邻域在四个分支中三个生成相同终点，未通过优势判据。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-550
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 移动测点的等预算闭环设计
dataset_scope: 36833、59410 各两个分支，每轮 13 点五轮等面积设计，192 网格 FEM 复算
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-550_202612202043
---

# 移动测点的等预算闭环设计

每个分支按三种策略各请求 65 次场计算。移动组在 36833 两分支都更新两次中心，在 59410 两分支分别更新一次和零次。只有 59410 形状分支的移动组与固定小邻域组终点不同。移动测点对已有选址的影响有限。

| 起点与分支 | 原样 | 固定小邻域 | 追踪邻域 | 固定大邻域 |
|---|---:|---:|---:|---:|
| 36833 禁止 | 0.010153 | 0.012994 | 0.012994 | 0.012868 |
| 36833 完整 | 0.010261 | 0.013038 | 0.013038 | 0.013099 |
| 59410 形状 | −0.000861 | 0.001650 | 0.001706 | 0.001451 |
| 59410 交互 | −0.000408 | 0.001745 | 0.001745 | 0.001208 |

表中为 330 点 FEM 有符号带宽。三组都将 59410 的名义负宽改为正宽。跟踪组相对固定小邻域在 36833 打平，未通过两个起点均提高的判据。等预算比较仅限请求点数，运行对相同任务去重。551 将对九个不同新终点独立复核，特别检查是否再次漏掉远端峰。

[逐例](../../../runs/20261220/EXP-INV-550_202612202043/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-550_202612202043/verified.sha256)

[方案](../../../experiments/research/EXP-INV-550-移动测点的等预算闭环设计.md) · [统计](../../../runs/20261220/EXP-INV-550_202612202043/metrics.json)
