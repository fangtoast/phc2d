---
title: EXP-INV-881 带边残差学习与设计选择
summary: 残差网络将第四带带边误差降低约一半，三项设计选择均未稳定胜过岭回归。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-881
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 带边残差学习与设计选择
dataset_scope: 862 已揭盲开发组，61 组 366 个起点，2533 个不同修改，按噪声组五折。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261222/EXP-INV-881_202612220828
---

# 带边残差学习与设计选择

在原样与九个推荐的固定候选池内，三次初始化平均后，第三带峰值平均绝对误差由 0.000179 降至 0.000176，第四带谷值由 0.000199 降至 0.000101。以下是有限元回放的达标起点数。

| 选择方式 | 开隙 | 调准 | 覆盖 |
|---|---:|---:|---:|
| 原逐点策略 | 247 | 76 | 156 |
| 同池物理评分 | 247 | 75 | 157 |
| 岭回归残差 | 247 | 75 | 158 |
| 神经网络残差 | 247 | 75 | 158 |
| 同池事后可达 | 247 | 76 | 158 |

[逐例可达性](../../../runs/20261222/EXP-INV-881_202612220828/attainable.json) 由 862 的频率表单独复算，并重载全部 15 份网络权重核对折外输出。119 个起点没有开隙候选。逐点策略已经找到全部 25 个从闭隙转为开隙的机会。两种残差方法均补回 128、170 号覆盖，均错过 275 号调准。神经网络相对岭回归的命中加权带宽平均差为零。九项中只有相对原逐点策略的覆盖比较通过。

继续在固定终点中重排无法增加开隙数量。下一步优先在尚未开隙的原样上提出新的位置与修改幅度，并在相同评估预算下比较。此结论仅限开发组，880 不参与训练和选择。

[逐例](../../../runs/20261222/EXP-INV-881_202612220828/contrast.csv) · [核验](../../../runs/20261222/EXP-INV-881_202612220828/verified.sha256)

[方案](../../../experiments/research/EXP-INV-881-带边残差学习与设计选择.md) · [统计](../../../runs/20261222/EXP-INV-881_202612220828/metrics.json)
