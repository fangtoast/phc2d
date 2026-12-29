---
title: EXP-INV-638 同带直边方向复查
summary: 两组直边同带比较中，增料降频对法向分量更敏感，减料升频对切向分量更敏感。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-638
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 同带直边方向复查
dataset_scope: 614 和 633 两组共 161 个起点，直边同位置两处第三带响应。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-638_202612210313
---

# 同带直边方向复查

比较同一位置在第三带两个波矢上的相对频移，按增减料校正方向并除以位置总梯度能量。下表为法向占比高减低，各起点先取中位数再等权平均，括号为起点数。法向占比相差至少 0.2，原始和五峰终点的局部窗口一致。

| 样本 | 增料 x 法向 | 增料 y 法向 | 减料 x 法向 | 减料 y 法向 |
|---|---:|---:|---:|---:|
| 旧组 | +0.0800（73） | +0.0784（74） | −0.0782（68） | −0.0868（71） |
| 新组 | +0.0775（84） | +0.0733（83） | −0.0810（80） | −0.0798（73） |

八项 99.375% 区间都在预期方向，均满足组数要求。该比较复用已有计算，未使用训练系数。法向指介质直边法线，能量取 TE 标量场梯度的两个分量。结论限于选中的平直位置与两个波矢，不排除模式及局部场形状的影响。639 检查材料改动变小时，差异能否随之缩小。

[逐位置](../../../runs/20261221/EXP-INV-638_202612210313/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-638_202612210313/verified.sha256)

[方案](../../../experiments/research/EXP-INV-638-同带直边方向复查.md) · [统计](../../../runs/20261221/EXP-INV-638_202612210313/metrics.json)
