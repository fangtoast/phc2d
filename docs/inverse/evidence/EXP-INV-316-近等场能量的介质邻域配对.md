---
title: EXP-INV-316 近等场能量的介质邻域配对
summary: 在同量、相近场能量的动作中，周围介质占比高时，增料降频更多，减料升频更少。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-316
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 近等场能量的介质邻域配对
dataset_scope: 218 的 32 个开发起点，B3–B4 TE 四点频谱
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-316_202612200222
---

# 近等场能量的介质邻域配对

在同一起点、修改方向、面积、波矢和带序下，匹配修改区的场能量和同向修改占比。原介质占比较高的一侧，增加介质时频率下降更多，移除介质时上升更少。两个方向的平均关联均通过预设判据。

| 方向 | 模态配对数 | 负差起点 | 单位场能量相对频移差及 97.5% 区间 | 未除能量的相对频移差 |
|---|---:|---:|---:|---:|
| 增料 | 341 | 32/32 | −0.638 [−0.719, −0.553] | −0.001960 |
| 减料 | 329 | 24/32 | −0.245 [−0.383, −0.104] | −0.001884 |

主比较允许场能量相差均值的 5%，两侧场加权介质占比平均相差约 0.069。收紧到 2% 或放宽到 10%，两个方向的区间仍全负。配对共享动作，重采样单位为起点。位置和形状仍可能影响结果。

结合 [315](EXP-INV-315-局部频移方向与选址.md)，方向关联在集中动作中仍可见，分散动作上学到的线性系数却不能直接沿用。下一步在独立结构上检查该关联，并检验限制频移方向且区分动作形状的模型能否改善实际带边选择。四点配对没有验证全区带边转移。

[方案](../../../experiments/research/EXP-INV-316-近等场能量的介质邻域配对.md) · [配对](../../../runs/20261220/EXP-INV-316_202612200222/pairs.csv) · [分组](../../../runs/20261220/EXP-INV-316_202612200222/groups.csv) · [区间](../../../runs/20261220/EXP-INV-316_202612200222/metrics.json)
