---
title: EXP-DAT-178 多带对回灌诊断
summary: 新增780个开发查询标签后，B3带边误差降低，B7检出仍低、B9误报波动。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-178
evidence_level: surrogate_held_out
evidence_date: 2026-11-23
evidence_scope: 三个匹配种子在481个原开发留出晶胞上的81点带边与开隙诊断
dataset_scope: EXP-DAT-169数据及EXP-DAT-171、176开发查询标签
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-178_202611230520
---

<!--
  Matched multiband incremental training diagnostic.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-178 多带对回灌诊断

在相同多带对训练目标、模型结构和三个匹配种子下，向原训练数据增加 EXP-DAT-171 与176 的780个开发查询标签。481个原开发留出晶胞在两个版本中完全一致，新增数据未包含 EXP-DAT-175 的冻结评估候选。[数据来源](../../../runs/20261123/EXP-DAT-178_202611230520/split_summary.json) · [逐种子诊断](../../../runs/20261123/EXP-DAT-178_202611230520/validation_comparison.json)

| 带对 | 原数据：带边平均绝对误差，三种子 | 扩充数据：带边平均绝对误差，三种子 | 开隙检出与误报变化 |
|---|---|---|---|
| B3 | 0.01023、0.01016、0.01108 | 0.00911、0.00929、0.00946 | 21个真实开隙中检出从10、10、12变为5、5、8；误报从17、15、22变为3、5、7 |
| B7 | 0.01077、0.01030、0.01036 | 0.00977、0.01001、0.01024 | 55个真实开隙中检出从0、0、0变为0、1、1；误报从14、3、4变为0、8、19 |
| B9 | 0.00736、0.00747、0.00821 | 0.00887、0.00730、0.00786 | 126个真实开隙中检出从24、9、38变为27、39、79；误报从23、9、42变为25、45、114 |

误差基于81点带边，留出集曾用于此前开发诊断；B3误差降低并伴随更保守的开隙预测，B7检出仍低，B9误报随种子变化。EXP-DAT-171、176已用于扩充训练，不能再将其视为回灌后模型的独立测试。下一步须在新候选池与同预算随机组前瞻比较可靠目标命中。[实验方案](../../../experiments/research/EXP-DAT-178-多带对标签回灌训练.md)
