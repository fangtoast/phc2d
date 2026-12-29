---
title: EXP-INV-380 调频与对称覆盖范围
summary: 64 像素组两法均命中 92 次，目标左右各 1% 同时覆盖为 87 与 47 次。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-380
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 调频与对称覆盖范围
dataset_scope: 320 已揭盲的 26 个完整起点，每档 104 次，事后分解
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-380_202612200752
---

# 调频与对称覆盖范围

[320](EXP-INV-320-独立双目标全区复核.md) 中，裕量法相比覆盖法，平均带隙较窄，但中心更靠近指定频率。裕量等于半宽减去中心到目标的距离。下表为配对差值，单位为归一化频率的百万分之一，括号是描述性 95% 起点配对区间。

| 每步像素 | 半宽变化 | 中心偏差减少 | 可同时覆盖的半径增量 |
|---|---:|---:|---:|
| 32 | −1975 [−2529, −1465] | 5249 [4332, 6137] | 3115 [2492, 3676] |
| 64 | −2782 [−3641, −1961] | 7248 [5798, 8711] | 4240 [3282, 5176] |

目标落在隙外时，可同时覆盖半径记零。两档有符号裕量增量中，仅 158、227 来自减轻落空程度，其余来自正裕量增加。两档覆盖法选择减料、裕量法改增料的次数分别为 42 和 26。

| 目标左右各扩展 | 32 像素裕量法 / 覆盖法 | 64 像素裕量法 / 覆盖法 |
|---|---:|---:|
| 0 | 93 / 92 | 92 / 92 |
| 1% | 76 / 26 | 87 / 47 |
| 2% | 19 / 6 | 52 / 16 |
| 5% | 0 / 0 | 1 / 0 |

扣除两项数值误差后，1% 窗口下分别为 75 / 26 和 87 / 44。窗口在看到原始结果后选取，不用于训练或重新选址。结论限于两个指定中心频率和当前全区采样。后续应预先固定窗口，在新起点上评价。

[全部窗口](../../../runs/20261220/EXP-INV-380_202612200752/windows.csv) · [核验](../../../runs/20261220/EXP-INV-380_202612200752/verified.sha256)

[方案](../../../experiments/research/EXP-INV-380-调频与对称覆盖范围.md) · [统计](../../../runs/20261220/EXP-INV-380_202612200752/metrics.json)
