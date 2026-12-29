---
title: EXP-INV-424 固定带边邻域调频扩展
summary: 固定邻域扩展组十四对终点相同，另四对两升两降，七号失去采样覆盖
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-424
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 固定带边邻域调频扩展
dataset_scope: 排除 416 的四例后其余 18 个开发起点，0.49 目标，有限元 183 点含重复
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-424_202612201102
---

# 固定带边邻域调频扩展

四点选址与固定邻域选址在共同复核点上的覆盖从 15/18 变为 14/18。平均裕量变化为 +100，按起点配对重抽样 95% 区间 [−401,732]，未通过。14 对终点完全相同。下表以归一化频率的百万分之一列出其余四对的裕量。

| 起点 | 四点选址 | 固定邻域 |
|---|---:|---:|
| 0 | −9341 | −9909 |
| 3 | −23409 | −19022 |
| 6 | −30432 | −29846 |
| 7 | 796 | −1807 |

7 号第一步的两个方案都增加 64 像素，但位置相差 74 像素。第七步各自四点裕量为 −4931 与 −3374，固定邻域仍领先。最后一步四点法追加 36 像素，固定法追加 14 像素。固定法预判 −1703，22 点实算 −1739，扩大采样后 −1807。最终在只看四点时也已经落后。两条路径在最后一步前已经不同，不能据此将退步归因于增料量。

[426](../../../experiments/research/EXP-INV-426-固定邻域调频扩展全区复核.md) 复核全区。此次对照没有证明应在所有结构上固定增加测点。

[终点](../../../runs/20261220/EXP-INV-424_202612201102/choices.csv) · [九状态](../../../runs/20261220/EXP-INV-424_202612201102/paths.csv) · [末步回放](../../../runs/20261220/EXP-INV-424_202612201102/step7.csv) · [核验](../../../runs/20261220/EXP-INV-424_202612201102/trajectory.sha256)

[方案](../../../experiments/research/EXP-INV-424-固定带边邻域调频扩展.md) · [统计](../../../runs/20261220/EXP-INV-424_202612201102/metrics.json)
