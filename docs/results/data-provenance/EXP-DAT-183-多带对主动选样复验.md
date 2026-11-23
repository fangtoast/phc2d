---
title: EXP-DAT-183 多带对主动选样复验
summary: 新候选池密集复核后，B7回灌模型三次确认19、21、16个命中，随机确认6个。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-183
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 独立候选池冻结选样、81点粗筛及43个粗覆盖候选密集复核
dataset_scope: B7和B9独立开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-183_202611230900
---

<!--
  Replication of active selection in an independent candidate pool.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-183 多带对主动选样复验

新候选池针对 B7 / 0.59 和 B9 / 0.95 各生成256个开发结构。MPB计算前冻结回灌前后三个匹配种子和共享随机组，每组64次查询。全部512个候选完成81点十带 MPB 粗筛。[冻结名单](../../../runs/20261123/EXP-DAT-183_202611230900/comparison/selection_frozen.json) · [粗筛对照](../../../runs/20261123/EXP-DAT-183_202611230900/comparison/coarse_comparison.json)

| 目标 | 原数据模型三种子粗覆盖 / 64 | 回灌模型三种子粗覆盖 / 64 | 随机 / 64 |
|---|---|---|---:|
| B7 / 0.59 | 17、14、17 | 31、33、26 | 9 |
| B9 / 0.95 | 1、1、1 | 1、1、1 | 0 |

两个目标分别有42和1个候选粗覆盖，全部完成密集复核。各组已确认的可靠目标命中如下：

| 目标 | 原数据模型三种子 / 64 | 回灌模型三种子 / 64 | 随机 / 64 |
|---|---|---|---:|
| B7 / 0.59 | 9、7、13 | 19、21、16 | 6 |
| B9 / 0.95 | 0、0、0 | 0、0、0 | 0 |

B7 三个匹配种子均高于原模型，且高于共享随机组；B9唯一粗覆盖候选未保留稳定带隙。各模型种子共用候选池、组间结构重叠，粗阴性未全部密集复核，可靠命中是已确认下限；这些结果不是生成器筛选前命中率。[密集对照](../../../runs/20261123/EXP-DAT-183_202611230900/comparison/dense_comparison.json)[密集复核输入](../../../runs/20261123/EXP-DAT-183_202611230900/refine_inputs/manifest.json) · [实验方案](../../../experiments/research/EXP-DAT-183-多带对主动选样独立复验.md) · [前一批对照](EXP-DAT-179-多带对回灌前瞻粗筛.md)
