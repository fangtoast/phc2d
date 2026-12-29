---
title: EXP-INV-398 同一修改的响应与选择
summary: 703 对修改中频谱校正降低带边误差，加入邻域几何后未稳定改善选择。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-398
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 同一修改的响应与选择
dataset_scope: 396 的 22 个开发起点，703 对去重修改，68 个多候选母体各评两目标。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-398_202612200919
---

# 同一修改的响应与选择

复用 [396](EXP-INV-396-几何响应闭环调频.md) 四点有限元轨迹，给三种方法相同的修改和实算母体信息。下表按起点等权，单位为归一化频率的百万分之一，越低越好。

| 估计方式 | 第三带峰移误差 | 第四带谷移误差 | 两带平均 | 池内选择遗憾 |
|---|---:|---:|---:|---:|
| 场扰动估计 | 1796 | 2190 | 1993 | 179 |
| 频谱校正 | 1098 | 1000 | 1049 | 91 |
| 再加邻域占比 | 1120 | 946 | 1033 | 112 |

加入邻域占比后，四点逐频误差均值下降 31.5，98.33% 配对区间为 [−64.2, −1.7]。两带平均误差差值区间为 [−54.9, 23.8]，遗憾差值区间为 [−14.5, 50.9]，未通过联合判据。

136 次选择中有 30 次两模型意见不同，涉及 18 个起点。全部分歧都发生在两个修改之间。加入邻域信息后 9 次改善、21 次退步，其中 13 次退步受第四带谷值限制，8 次受第三带峰值限制。下一步可比较同一母体两个修改之间的带边响应差，检验模型能否预测优劣反转。

池内候选来自既有轨迹，部分目标使用了另一目标产生的候选。结果只解释已访问状态，不能代替独立全区评价。

[逐修改](../../../runs/20261220/EXP-INV-398_202612200919/errors.csv) · [分歧](../../../runs/20261220/EXP-INV-398_202612200919/disagreements.csv) · [核验](../../../runs/20261220/EXP-INV-398_202612200919/diagnostic.sha256)

[方案](../../../experiments/research/EXP-INV-398-同一修改的响应与选择.md) · [统计](../../../runs/20261220/EXP-INV-398_202612200919/metrics.json)
