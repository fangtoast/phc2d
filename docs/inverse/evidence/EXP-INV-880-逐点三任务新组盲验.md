---
title: EXP-INV-880 逐点三任务新组盲验
summary: 同一生成器新噪声盲验九项比较通过，139 个明确闭隙起点中逐点法开隙 21 个，同幅总场开隙 2 个。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-880
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 逐点三任务新组盲验
dataset_scope: 58 组 348 个起点，3115 个去重掩膜，未进行加工筛查。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261222/EXP-INV-880_202612220807
---

# 逐点三任务新组盲验

各任务分别选结构。标称和带边各内缩采样与分辨率误差之和两种口径下，三个任务对三种基线的连续指标和达标数门槛均通过。下表列内缩后达标数，保留四法共同有效者。

| 任务 | 有效起点 | 总场 | 逐点 | 旧方法 | 同方向同量总场 |
|---|---:|---:|---:|---:|---:|
| 开隙 | 342 | 210 | 224 | 209 | 199 |
| 调准 | 338 | 67 | 75 | 69 | 50 |
| 覆盖 | 341 | 131 | 150 | 118 | 116 |

相对同方向同量总场，逐点法的非负相对带宽平均增加 0.005983，校正区间 [0.004850, 0.007114]。194 个共同开隙起点的中心绝对误差减少 0.000423，区间 [0.000337, 0.000509]。命中加权相对带宽增加 0.005442，区间 [0.003642, 0.007516]。分组重抽样基于 58 个噪声组。达标数分别新增 25、25、34，均无丢失。

单列原样外扩仍闭隙且四臂均有效的 139 例，总场、逐点、旧方法和同幅总场分别使 7、21、6、2 例内缩后开隙。逐点法保留同幅对照的两例并新增 19 例。这里验证了固定材料、同一生成器新噪声上的分散选址，不能推断跨生成器或实际加工性能。M9 分配 2352.06 核时，32 个分片完成，WSL 逐例核验。按用户决定本轮后暂停。

[逐例](../../../runs/20261222/EXP-INV-880_202612220807/contrast.csv) · [核验](../../../runs/20261222/EXP-INV-880_202612220807/verified.sha256)

[方案](../../../experiments/research/EXP-INV-880-逐点三任务新组盲验.md) · [统计](../../../runs/20261222/EXP-INV-880_202612220807/metrics.json)
