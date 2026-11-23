---
title: EXP-DAT-179 多带对回灌前瞻粗筛
summary: 新候选池B7可靠命中中回灌后两个匹配种子提高、一个持平。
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
evidence_scope: 新候选池冻结名单各64次查询的81点MPB与41个目标粗覆盖候选密集复核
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

目标粗覆盖者密集复核后，各组已确认可靠目标命中如下：

| 目标 | 原数据模型三种子 / 64 | 回灌模型三种子 / 64 | 随机 / 64 |
|---|---|---|---:|
| B7 / 0.59 | 7、6、14 | 16、17、14 | 7 |
| B9 / 0.95 | 0、0、0 | 0、0、0 | 0 |

B7两个匹配种子增加、一个持平；B9唯一粗覆盖候选复核后未保留稳定带隙。组间候选重叠且共用各自目标子池，粗阴性未全部密集复核，上表是已确认命中下限。结果比较候选选样，生成器筛选前命中率仍需另行检验。[密集对照](../../../runs/20261123/EXP-DAT-179_202611230600/comparison/dense_comparison.json) · [实验方案](../../../experiments/research/EXP-DAT-179-多带对回灌独立前瞻.md) · [数据与模型诊断](EXP-DAT-178-多带对回灌诊断.md)

对每个目标各32个粗阴性执行密集抽查，均未发现可靠目标漏判；未抽查对象仍未知。[抽查结果](EXP-DAT-181-多带对粗阴性抽查.md)
