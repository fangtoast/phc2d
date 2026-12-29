---
title: EXP-INV-451 更新峰位的增减料交叉干预
summary: 36 号只替换增料位置已有有限点正宽，只替换减料位置接近零，联合替换更宽。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-451
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 更新峰位的增减料交叉干预
dataset_scope: 444 的 19 组续搜结构，283 点 FEM 交叉干预
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-451_202612201353
---

# 更新峰位的增减料交叉干预

36 号两套方案的续搜都增加和移除各 20 个像素。只替换增料位置使第三带峰下降 0.002292，同时第四带谷下降 0.001167，足以在本轮测点打开带隙。只替换减料位置主要抬高第四带谷，宽度仍接近零。

| 36 号使用的位置 | 第三带峰 | 第四带谷 | 有符号宽度 |
|---|---:|---:|---:|
| 两者沿用旧方案 | 0.580506 | 0.579708 | −0.000798 |
| 仅换增料 | 0.578215 | 0.578541 | 0.000326 |
| 仅换减料 | 0.580457 | 0.580425 | −0.000032 |
| 两者均换 | 0.578009 | 0.579321 | 0.001312 |

19 组中四种组合正宽数依次为 7、8、7、8。仅 8 组两套终点几何不同。增料、减料位置对宽度的平均贡献分别为 0.000299、0.000159，98.33% 区间分别为 [0.000013, 0.000641] 和 [0.000015, 0.000340]。去掉 36 号后均值仍为 0.000247 和 0.000119。交互项均值 −0.000023，区间跨零。25 号两项贡献都为负。

[454](../../../experiments/research/EXP-INV-454-增减位置交叉终点全区复核.md) 复核全部 16 个不同混合终点。单位置效应另见 [453](../../../experiments/research/EXP-INV-453-等面积单位置替换与带边归因.md) 的预设比较。

[逐组拆分](../../../runs/20261220/EXP-INV-451_202612201353/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-451_202612201353/verified.sha256)

[方案](../../../experiments/research/EXP-INV-451-更新峰位的增减料交叉干预.md) · [统计](../../../runs/20261220/EXP-INV-451_202612201353/metrics.json)
