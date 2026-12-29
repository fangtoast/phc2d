---
title: EXP-INV-582 原样竞争峰预警回放
summary: 原样预选一个分散高点识别 41 次误判，四点识别 47 次，八点直接取高值更好。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-582
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 原样竞争峰预警回放
dataset_scope: 581 的 97 个起点，四种终点，第三带预警开发回放
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-582_202612202252
---

# 原样竞争峰预警回放

下表为检出的误判次数和其中次序翻转次数，分母分别为 56 和 45。额外位置全由原样选出，预警使用修改后的第三带实算频率。

| 选点 | 1 点 | 2 点 | 4 点 | 8 点 |
|---|---:|---:|---:|---:|
| 直接取高值 | 21 / 20 | 41 / 33 | 45 / 36 | 53 / 44 |
| 分散高值 | 41 / 33 | 44 / 36 | 47 / 39 | 47 / 39 |
| 最远点 | 14 / 14 | 27 / 27 | 28 / 28 | 32 / 32 |

四点主比较通过。分散高值分别识别四臂 11、12、12、12 次误判，覆盖 16 个起点。八点时直接取高值反超。应把分散选点与邻近加密分开比较。该回放共享原样，已知原样密集频谱，未测端到端加速。预警只能排查假阳性，下一步检验把竞争位置直接加入修改目标能否增加开隙。

[回放](../../../runs/20261220/EXP-INV-582_202612202252/replay.py) · [核验](../../../runs/20261220/EXP-INV-582_202612202252/verified.sha256)

[方案](../../../experiments/research/EXP-INV-582-原样竞争峰预警回放.md) · [统计](../../../runs/20261220/EXP-INV-582_202612202252/metrics.json)
