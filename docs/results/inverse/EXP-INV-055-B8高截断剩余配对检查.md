---
title: EXP-INV-055 B8 高截断剩余配对检查
summary: 高截断在剩余 56 对降低带边误差并提高方向一致数，但仍有反例。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-09
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-055
evidence_level: solver_replay
evidence_date: 2026-12-09
evidence_scope: 64 对生成晶胞中先前未选的 56 对及完整汇总
dataset_scope: EXP-INV-052 四母系及七母系输出
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261209/EXP-INV-055_202612092136
---

<!--
  Record the B8 high-cutoff remaining-pair check.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-055 B8 高截断剩余配对检查

**截断 15 在此前未选的 56 对中降低了带边误差并提高带宽变化的方向一致数，但依然存在反向预测。** 对可分辨的密集 MPB 带宽变化，截断 5 与 15 分别有 24/35 和 31/35 对方向一致；这些晶胞及物理结果已参与开发，不是新的独立生成批次。[实验规格](../../../experiments/research/EXP-INV-055-B8高截断剩余配对检查.md) · [逐对比较](../../../runs/20261209/EXP-INV-055_202612092136/comparison.json)

| 范围 | 截断 | B8 / B9 平均绝对误差 | B8 方向一致 | B9 方向一致 | 带宽方向一致 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 剩余 56 对 | 5 | 0.0574 / 0.0587 | 32/41 | 35/41 | 24/35 |
| 剩余 56 对 | 15 | 0.0137 / 0.0143 | 37/41 | 39/41 | 31/35 |
| 全部 64 对 | 5 | 0.0566 / 0.0579 | 39/49 | 41/48 | 29/43 |
| 全部 64 对 | 15 | 0.0135 / 0.0141 | 45/49 | 46/48 | 37/43 |

绝对误差比较同一 9×9 MPB 网格，方向以两端数值门通过的密集带边为准：单边变化须超过两端不确定度之和，带宽变化须超过该和的两倍。其余 56 对与先前按物理结果选择的 8 对分开统计；两部分属于同一训练种子与噪声批。[高截断逐掩膜预测](../../../runs/20261209/EXP-INV-055_202612092136/predictions.csv) · [先前 8 对](EXP-INV-054-B8平面波截断收敛.md)

本检查复用已完成 MPB，零新增频谱和训练。RTX 5090 运行墙钟 121.73 秒，保守计约 0.0339 GPU 卡时。[运行结果](../../../runs/20261209/EXP-INV-055_202612092136/results.json)

高截断可作为小规模扰动方向验证的候选信号，仍不能用其绝对值验收 0.80。要服务最终目标，还需验证它能否将纯噪声生成输出推向经 MPB 确认的开隙和目标覆盖，再执行三种子与调频门。