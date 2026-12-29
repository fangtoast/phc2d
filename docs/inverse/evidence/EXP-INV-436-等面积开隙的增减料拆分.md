---
title: EXP-INV-436 等面积开隙的增减料拆分
summary: 标记组增减料位置分别作用于两个带边，等面积交换优于局部邻居数匹配的随机位置
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-436
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 等面积开隙的增减料拆分
dataset_scope: 434 的 15 个开发起点，等面积交换拆分，TE B3–B4 加密 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-436_202612201146
---

# 等面积开隙的增减料拆分

选中的 20 个增料点单独使用，第三带峰平均降低 0.005567，第四带谷也降低 0.001367。20 个去料点单独使用，第四带谷平均升高 0.005407，第三带峰也升高 0.001393。两种操作各自对有利一侧的作用更强。合并后，15 例均同时压低第三带峰、抬高第四带谷，且宽度增量都超过任一单项。

| 干预 | 平均宽度增量 | 改善数 | 正宽数 |
|---|---:|---:|---:|
| 仅保留增料位置 | +0.004200 | 15 | 1 |
| 仅保留去料位置 | +0.004014 | 15 | 1 |
| 两组位置合并 | +0.008104 | 15 | 7 |
| 匹配原相别与四邻域介质数的随机交换 | −0.004989 | 0 | 0 |

两个单项分别仅在 14 号正宽。单独增料、单独去料相对原样的宽度增量 98.33% 区间分别为 [0.003301,0.005249]、[0.002875,0.005427]。合并相对随机交换的对应区间为 [0.011783,0.014468]。三项均通过。

合并增量减去两单项之和平均为 −0.000110，区间 [−0.000364,0.000188]，逐例差的绝对值平均为 0.000314，最大 0.001141。未证实正向协同，逐例不能假设精确可加。随机对照每例仅一组，未匹配连片形状。[437](../../../experiments/research/EXP-INV-437-等面积开隙独立起点筛查.md) 另取新样本。合并终点全区表现待 [435](../../../experiments/research/EXP-INV-435-双向调节开隙全区复核.md) 复核。

[干预配对](../../../runs/20261220/EXP-INV-436_202612201146/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-436_202612201146/verified.sha256)

[方案](../../../experiments/research/EXP-INV-436-等面积开隙的增减料拆分.md) · [统计](../../../runs/20261220/EXP-INV-436_202612201146/metrics.json)
