---
title: EXP-DAT-179 多带对回灌前瞻粗筛
summary: 新候选池B7目标粗筛中回灌组三种子均高于匹配未回灌模型和随机组。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-179
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 新候选池冻结模型和随机名单各64次查询的81点MPB对照
dataset_scope: B7与B9独立开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-179_202611230600
---

<!--
  Independent prospective coarse comparison after multiband retraining.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-179 多带对回灌前瞻粗筛

对新生成的 B7 / 0.59、B9 / 0.95 各256个开发候选，物理计算前冻结回灌前后三个匹配种子和共享随机组，每组64次查询；全部候选完成81点十带 MPB 粗筛。[冻结名单](../../../runs/20261123/EXP-DAT-179_202611230600/comparison/selection_frozen.json) · [逐组对照](../../../runs/20261123/EXP-DAT-179_202611230600/comparison/coarse_comparison.json)

| 目标 | 原数据模型三种子粗覆盖 / 64 | 回灌模型三种子粗覆盖 / 64 | 随机 / 64 |
|---|---|---|---:|
| B7 / 0.59 | 10、11、19 | 24、25、23 | 12 |
| B9 / 0.95 | 1、1、1 | 1、1、1 | 0 |

组间候选重叠且共用各自目标子池；B9只有一个粗覆盖候选，该结构经密集复核后未保留稳定带隙，故各模型组目前没有已确认的 B9 可靠命中。B7粗覆盖者仍在密集复核，粗阴性也未全部密集复核。结果比较候选选样，生成器筛选前命中率仍需另行检验。[B9复核](../../../runs/20261123/EXP-DAT-179_202611230600/b9_0_950_refinement_results.json) · [实验方案](../../../experiments/research/EXP-DAT-179-多带对回灌独立前瞻.md) · [数据与模型诊断](EXP-DAT-178-多带对回灌诊断.md)
