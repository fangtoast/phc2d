---
title: EXP-DAT-177 B7B9选样粗筛
summary: 同候选池和64次预算下，B7模型已确认可靠命中10至14个、随机3个。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-177
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 两个目标子池中固定模型与随机组各64次查询的粗算及目标粗覆盖候选密集复核
dataset_scope: EXP-DAT-176开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-177_202611230500
---

<!--
  Prospective model versus random selection coarse comparison.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-177 B7B9选样粗筛

在 MPB 计算前，对 B7 / 0.59 与 B9 / 0.95 各自256个候选，冻结三个 EXP-DAT-169 模型种子与共享随机组各64次查询；全部候选随后经81点十带 MPB 粗算。[冻结名单](../../../runs/20261123/EXP-DAT-177_202611230500/selection_frozen.json) · [逐组对照](../../../runs/20261123/EXP-DAT-177_202611230500/coarse_comparison.json)

| 目标 | 模型三个种子粗覆盖 / 64 | 随机粗覆盖 / 64 |
|---|---|---:|
| B7 / 0.59 | 18、24、19 | 7 |
| B9 / 0.95 | 2、2、2 | 0 |

目标粗覆盖候选密集复核后，各组已确认可靠覆盖如下：

| 目标 | 模型三个种子已确认可靠命中 / 64 | 随机已确认 / 64 |
|---|---|---:|
| B7 / 0.59 | 10、14、11 | 3 |
| B9 / 0.95 | 1、1、1 | 0 |

组间结构和候选池重叠，三个种子不是独立候选池；三个 B9 模型组包含同一个可靠结构。粗阴性未全部密集复核，上表为已确认命中下限。结果衡量物理求解前的候选选样，而非生成器筛选前命中率。[密集对照](../../../runs/20261123/EXP-DAT-177_202611230500/dense_comparison.json) · [实验方案](../../../experiments/research/EXP-DAT-177-B7B9条件选样前瞻对照.md) · [候选结果](EXP-DAT-176-B7B9稀缺频率粗筛.md)
