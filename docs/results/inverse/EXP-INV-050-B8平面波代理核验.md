---
title: EXP-INV-050 B8 平面波代理核验
summary: 两档有限截断的 B8 绝对带边误差较大；可分辨局部方向一致但证据有限。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-09
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-050
evidence_level: solver_replay
evidence_date: 2026-12-09
evidence_scope: 单种子同噪声 64 对掩膜的 PWE 与既有 MPB 9×9 网格对照
dataset_scope: EXP-INV-047 高曝光与 EXP-INV-048 代理引导输出
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261209/EXP-INV-050_202612091739
---

<!--
  Record the B8 differentiable PWE preflight.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-050 B8 平面波代理核验

**现有有限截断 PWE 的绝对带边误差远大于 B8 / 0.80 所需裕量，不能直接以其预测值验收目标覆盖。** 截断 5 相对 3 有所改善，但 B8、B9 平均绝对误差仍约为 0.055 和 0.057；固定四个编号的梯度均为有限值。[实验规格](../../../experiments/research/EXP-INV-050-B8平面波代理核验.md) · [逐候选比较](../../../runs/20261209/EXP-INV-050_202612091739/pwe_vs_mpb.csv)

| 截断 | B8 平均绝对误差 | B9 平均绝对误差 | 宽度平均绝对误差 | 中心频率平均偏差 |
| --- | ---: | ---: | ---: | ---: |
| 3 | 0.1359 | 0.1309 | 0.0159 | +0.1334 |
| 5 | 0.0554 | 0.0568 | 0.0069 | +0.0561 |

比较使用 128 条候选记录、相同 9×9 波矢的 PWE 与已有 MPB，含 19 对重复掩膜；数值是该开发批上的描述，而非独立泛化误差。对于两端均通过密集数值门、9×9 MPB 单条带边变化超过两端密算不确定度之和的配对，两档截断分别在 B8 的 15/15 和 B9 的 12/12 对上与 MPB 变化方向一致。此规则是回顾性筛选，不能保证别的扰动或最终密集带边也一致。[计算结果](../../../runs/20261209/EXP-INV-050_202612091739/results.json)

带隙宽度由两条边相减；按两端各两条带边误差的保守上界，即变化超过两端不确定度之和的两倍，只有 1 对宽度变化可分辨，两档 PWE 均与 MPB 同方向。这不足以确认宽度梯度可靠。绝对目标中心存在明显偏差，因此不直接套用未经校准的 0.80 中心引导；若继续探索，先取得跨样本的物理方向验证及独立批证据。[宽度核验](../../../runs/20261209/EXP-INV-050_202612091739/width_analysis.json)

本轮复用已有 MPB，未新增频谱或训练；记录的代理核验进程内耗时约 18.7 秒，含输入核验，不含进程初始化。最终交付仍需纯噪声生成、三种子各 64 张和密集 MPB 确认。
