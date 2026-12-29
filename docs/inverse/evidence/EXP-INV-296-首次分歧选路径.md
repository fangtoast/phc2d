---
title: EXP-INV-296 首次分歧选路径
summary: 全区回放中，首次分歧的分类型校准未提高整条路径的覆盖得分。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-296
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 首次分歧选路径
dataset_scope: 两套目标共用 32 个起点，冻结路线的四点与全区终点回放
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-296_202612200122
---

# 首次分歧选路径

全区回放未通过预设比较。固定目标 27 个完整起点中，分类型校准选路的平均覆盖得分为 0.12754，完整策略为 0.13058。两者名义差的 98⅓% 配对区间为 [−0.00828, 0.00005]。保守口径下分别为 0.12449 和 0.13058。等距 32 个起点上，名义得分分别为 0.10800 和 0.11299。

名义口径下，固定目标的 40 次当步和终点都有胜负的比较中有 17 次方向相反，等距目标为 20/49。用当步优劣决定后续是否允许交换存在局限。[294](EXP-INV-294-仅首次交换对照.md) 的四点干预也显示后续交换有额外收益。

[固定名义](../../../runs/20261220/EXP-INV-296_202612200122/fixed_nominal.json) · [固定保守](../../../runs/20261220/EXP-INV-296_202612200122/fixed_conservative.json) · [等距名义](../../../runs/20261220/EXP-INV-296_202612200122/symmetric_nominal.json) · [等距保守](../../../runs/20261220/EXP-INV-296_202612200122/symmetric_conservative.json)

## 四点对照

首次分歧按修改前预测二选一，后面始终使用所选策略。固定目标 50 个当步和最终得分均有差别的请求中 18 个方向相反，等距为 22/60。以 46 号的 0.49 为例，当步禁交换领先 0.07111，最终完整法却以 0.18137 超过禁交换的 0.17721。

| 目标 | 完整 | 禁交换 | 统一缩放选路径 | 分类型选路径 | 事后逐例最优 |
|---|---:|---:|---:|---:|---:|
| 固定 | 0.129262 | 0.110173 | 0.127070 | 0.126095 | 0.129634 |
| 等距 | 0.125091 | 0.117147 | 0.123463 | 0.121697 | 0.125658 |

分类型相对完整法分别 3 胜 11 负、4 胜 17 负，其余同分，命中数均与完整法相同。两条已有路径中即使逐例选择较好者，固定目标平均增量也只有 0.000372。四点下暂不继续调这项二选一策略。

[方案](../../../experiments/research/EXP-INV-296-首次分歧选路径.md) · [冻结选择](../../../runs/20261220/EXP-INV-296_202612200122/routes.csv) · [固定](../../../runs/20261220/EXP-INV-296_202612200122/fixed_proxy.json) · [等距](../../../runs/20261220/EXP-INV-296_202612200122/symmetric_proxy.json) · [路径上限](../../../runs/20261220/EXP-INV-296_202612200122/headroom.json)
