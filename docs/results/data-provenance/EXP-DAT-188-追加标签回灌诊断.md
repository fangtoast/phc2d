---
title: EXP-DAT-188 追加标签回灌诊断
summary: 追加1024条开发标签后B3带边误差下降，B7和B9开隙检出变得保守。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-188
evidence_level: surrogate_held_out
evidence_date: 2026-11-23
evidence_scope: 三个匹配种子在481个原开发留出晶胞上的81点带边与开隙诊断
dataset_scope: EXP-DAT-178数据及EXP-DAT-179、183开发查询标签
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-188_202611231400
---

<!--
  Matched multiband incremental training diagnostic.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-188 追加标签回灌诊断

追加两批共1,024个开发候选的81点粗标签后，B3带边平均误差在三个匹配种子下均下降；但模型对 B7 和 B9 的开隙预测变得更保守，不能认为追加标签后模型整体改善。[逐种子结果](../../../runs/20261123/EXP-DAT-188_202611231400/validation_comparison.json) · [数据与划分](../../../runs/20261123/EXP-DAT-188_202611231400/split_summary.json)

| 带对 | 带边平均绝对误差：追加前 | 追加后 | 实际开隙中的检出：追加前 → 追加后 | 误报：追加前 → 追加后 |
|---|---|---|---|---|
| B3 | 0.00911、0.00929、0.00946 | 0.00895、0.00900、0.00889 | 5、5、8 → 4、6、9 / 21 | 3、5、7 → 1、2、7 |
| B7 | 0.00977、0.01001、0.01024 | 0.01003、0.01061、0.00975 | 0、1、1 → 0、0、0 / 55 | 0、8、19 → 0、0、0 |
| B9 | 0.00887、0.00730、0.00786 | 0.00751、0.00804、0.00790 | 27、39、79 → 7、0、0 / 126 | 25、45、114 → 6、0、0 |

留出集已用于以往开发，以上是代理模型诊断，不是独立前瞻测试，也不是生成器命中率。B7与B9的预测排序仍可能提供选样信息，但必须在未参与训练的新候选池上，与旧模型及随机组做同预算 MPB 对照后才能判断。原模型予以保留，EXP-DAT-179与183已用于新模型训练，不能再充当其独立测试。[实验方案](../../../experiments/research/EXP-DAT-188-主动选样追加标签回灌.md)
