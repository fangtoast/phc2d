---
title: EXP-INV-391 双区减料未决补算
summary: 补算后 22 个起点全部可判，双向补算仍未胜过双向不补算。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-391
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 双区减料未决补算
dataset_scope: 377 后批全部 78 个结构，复核 6 号起点的 13 和 15
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-391_202612200830
---

# 双区减料未决补算

41 网格和局部加密后，13、15 的采样误差降至 0.000141 和 0.000363，分辨率误差分别为 0.000168 和 0.000202。两者均通过数值门。22 个起点的 44 次展宽选择均可判。双向排序加补算 HH 相对各对照的平均有符号带宽差如下，单位为归一化频率的百万分之一。

| 对照 | 差值 | 98.33% 区间 |
|---|---:|---:|
| 原样 | 4119 | [1395, 7445] |
| 直接相加并补算 AA | 104 | [10, 252] |
| 双向不补算 Hnone | −44 | [−231, 78] |

HH 与 Hnone 分别有 36、37 次正带宽，主比较未通过。在起点 6 的第二个先减区，四点补算把 13 改选为 15，四点带宽增加 0.000092，全区带宽却从 0.003523 降至 0.001016。

## 指定频率回放

同一批 22 个起点分别评价 0.44、0.49。沿用 [386](EXP-INV-386-带边残差与逐点复核.md) 冻结点序、更新一次和逐次更新均选中 44 次候选内最优，仅三次覆盖。0.44 保住一次，0.49 新增两次。41 次失败中 36 次所有选项的下带边高于目标，五次所有上带边低于目标。56 个减料方案两侧带边均高于原样。该池按展宽任务选出，仅凭重新排序无法补足降频方向。[选择](../../../runs/20261220/EXP-INV-386_202612200817/extended.json) · [逐项](../../../runs/20261220/EXP-INV-386_202612200817/extended_limits.csv) · [核验](../../../runs/20261220/EXP-INV-386_202612200817/extended_limits.sha256)

沿用 [389](EXP-INV-389-双区减料的调频门槛.md) 加原样峰位，门槛平均绝对误差从 0.000735 降至 0.000293。两目标均未改变接受与拒绝。前批仍有未决。[门槛](../../../runs/20261220/EXP-INV-389_202612200825/extended.json) · [核验](../../../runs/20261220/EXP-INV-389_202612200825/extended.sha256)

M9 两个失败作业及成功作业共计 5576 核秒。[逐项](../../../runs/20261220/EXP-INV-391_202612200830/design.csv) · [核验](../../../runs/20261220/EXP-INV-391_202612200830/outputs.sha256)

[方案](../../../experiments/research/EXP-INV-391-双区减料未决补算.md) · [统计](../../../runs/20261220/EXP-INV-391_202612200830/metrics.json)
