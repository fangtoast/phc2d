---
title: EXP-DAT-189 追加回灌前瞻粗筛
summary: 新候选池B7可靠命中新旧模型均高于随机，B9无已确认命中。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-189
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 独立候选池冻结选样、512个候选粗筛和50个粗覆盖候选密集复核
dataset_scope: B7和B9独立开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-189_202611231500
---

<!--
  Prospective active selection after additional label feedback.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-189 追加回灌前瞻粗筛

新候选池针对 B7 / 0.59 与 B9 / 0.95 各生成256个开发结构。MPB计算前冻结旧模型、新模型各三个匹配种子及共享随机组，每组查询64个；全部512个候选已完成81点十带 MPB 粗筛。[冻结名单](../../../runs/20261123/EXP-DAT-189_202611231500/comparison/selection_frozen.json) · [逐组对照](../../../runs/20261123/EXP-DAT-189_202611231500/comparison/coarse_comparison.json)

| 目标 | 旧模型三种子粗覆盖 / 64 | 新模型三种子粗覆盖 / 64 | 随机粗覆盖 / 64 |
|---|---|---|---:|
| B7 / 0.59 | 25、22、20 | 24、25、25 | 14 |
| B9 / 0.95 | 2、2、2 | 2、2、2 | 0 |

B7 两版模型均高于随机组，新模型相对旧模型的三个匹配种子分别少1个、多3个和多5个。B9 的两个粗覆盖结构均被六个模型组共同选中。全部50个各自目标粗覆盖候选已安排密集复核；粗覆盖不是可靠命中，不能将上表当作密集复核后的最终结果。[复核输入](../../../runs/20261123/EXP-DAT-189_202611231500/refine_inputs/manifest.json)

B9的两个粗覆盖候选已完成密集复核，均未保留稳定带隙，故六个模型组的已确认可靠命中均为0；共享随机组没有粗覆盖候选。粗阴性未全部密集复核，不能据此排除漏判。[B9阶段复核](../../../runs/20261123/EXP-DAT-189_202611231500/b9_dense_partial.json)

50个目标粗覆盖候选全部密集复核后，B7有44个保留稳定带隙，其中25个可靠覆盖0.59；B9两个均未保留稳定带隙。按冻结名单汇总各组已确认可靠目标命中：

| 目标 | 旧模型三种子 / 64 | 新模型三种子 / 64 | 随机 / 64 |
|---|---|---|---:|
| B7 / 0.59 | 18、15、13 | 15、16、16 | 7 |
| B9 / 0.95 | 0、0、0 | 0、0、0 | 0 |

B7两版均高于共享随机组；新模型相对旧模型分别少3个、多1个和多3个，未在所有种子下均改善。B9三种方法均无已确认命中。组间共享候选且粗阴性未全部密集复核，上表是已确认下限。[密集对照](../../../runs/20261123/EXP-DAT-189_202611231500/comparison/dense_comparison.json) · [逐目标复核](../../../runs/20261123/EXP-DAT-189_202611231500/dense_comparison.json)

各组共用候选池且组间有重叠；这是候选选样对照，不是生成器筛选前命中率。粗阴性未全部密集复核，后续可靠命中统计为已确认下限。[实验方案](../../../experiments/research/EXP-DAT-189-追加回灌独立前瞻对照.md)
