---
title: EXP-DAT-183 多带对主动选样复验
summary: 新候选池的81点粗筛中，B7回灌模型高于随机；43个目标粗覆盖候选待密集复核。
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
evidence_scope: 独立候选池冻结选样与81点十带MPB粗筛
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

两个目标分别有42和1个候选粗覆盖，正在密集复核；上表不是可靠目标命中，也不是生成器筛选前命中率。各模型种子共用候选池，粗阴性未全部密集复核。[密集复核输入](../../../runs/20261123/EXP-DAT-183_202611230900/refine_inputs/manifest.json) · [实验方案](../../../experiments/research/EXP-DAT-183-多带对主动选样独立复验.md) · [前一批对照](EXP-DAT-179-多带对回灌前瞻粗筛.md)
