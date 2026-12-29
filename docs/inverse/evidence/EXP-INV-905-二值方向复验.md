---
title: EXP-INV-905 二值方向复验
summary: 两个分叉时点均有四个带对的正向平均余量高于正交随机方向。
page_type: evidence
status: draft
audience: 光子晶体逆向设计研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-28
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-905
evidence_level: solver_replay
evidence_date: 2026-12-28
evidence_scope: 一次物理干预后无引导续采样
dataset_scope: 四个开发目标，各 16 个配对噪声，单先验
author: fangtoast
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261228/EXP-INV-905_202612280155
---

# 二值前向的更新方向能否改善最终 MPB 余量

**第 8 步和第 16 步均通过方向筛查。** 每个时点四个带对的平均余量都优于随机方向，汇总也高于反向与仅 TV。保留 [904](EXP-INV-904-二值前向与介电权重.md) 的二值 29 波、直接权重 0.25 和早段八步设置，进入三先验旧任务比较。[预设判据](../../../experiments/research/EXP-INV-905-二值方向复验.md)

|分叉位置|正向减仅 TV|正向减反向|正向减随机|对随机的配对 95% 区间|
|---|---:|---:|---:|---|
|第 8 步，主判据|0.00267|0.00468|0.00270|[0.00150, 0.00401]|
|第 16 步，补充|0.00108|0.00188|0.00111|[0.00058, 0.00170]|

余量取目标到两带边的较小有向距离，闭隙与失败样本保留。第 8 步相对随机的四个带对增量分别为 0.00223、0.00227、0.00151、0.00476。区间在四目标间同步重抽噪声一万次。两个位置均从无引导轨迹独立分叉，使用同一先验和噪声。[逐带结果](../../../runs/20261228/EXP-INV-905_202612280155/metrics.json)

第 8 步与第 16 步分别有 17/64 和 14/64 个零更新。其余物理位移 L2 为 0.55，已核验反向、正交与等范数。第 8 步正向有效命中 19/64，随机 18/64，仅 TV 17/64。方向判据依据余量，单次干预的有效命中差很小。直通导数只作为更新方向使用。[逐样本结果](../../../runs/20261228/EXP-INV-905_202612280155/history.csv)

先验 20262381 与 904 的两个先验不同。N40 单卡生成，M9 以 48 个单线程进程回算 334 个唯一结构，采用 r=64、居中 9×9 TE 网格。WSL Ubuntu meep_env [复算 8 个近带边结构](../../../runs/20261228/EXP-INV-905_202612280155/audit.json)，带边一致。
