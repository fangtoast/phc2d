---
title: EXP-INV-863 同向同幅带边选址对照
summary: 同方向同幅度时逐点选址多开隙 23 个、多调准 13 个、多覆盖 29 个。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-863
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 同向同幅带边选址对照
dataset_scope: 862 同组 366 个起点，复用相同掩膜并追加 347 个有限元结构
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-863_202612212320
---

# 同向同幅带边选址对照

控制修改方向、数量和最小间隔后，按总场能量重选位置。逐点法三项达标均有新增，未丢失原对照中的达标起点。下表区间按噪声组配对重抽并校正，对应连续评分。

| 任务 | 总场 | 逐点 | 平均改善及区间 |
|---|---:|---:|---|
| 开隙 | 224 | 247 | 相对带宽 0.00661 [0.00547, 0.00776] |
| 调准 | 63 | 76 | 221 个共同开隙的中心误差减少 0.000375 [0.000309, 0.000442] |
| 覆盖 | 127 | 156 | 命中加权相对带宽 0.00534 [0.00388, 0.00700] |

两个目标频率下均有增加。对照支持位置选择有用，但相同修改量不保证局部形态相同，也没有单独分离重选峰谷的作用。M9 分配 83.40 核时。下一步在相同掩膜上复核 MPB。

[逐例](../../../runs/20261221/EXP-INV-863_202612212320/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-863_202612212320/verified.sha256)

[方案](../../../experiments/research/EXP-INV-863-同向同幅带边选址对照.md) · [统计](../../../runs/20261221/EXP-INV-863_202612212320/metrics.json)
