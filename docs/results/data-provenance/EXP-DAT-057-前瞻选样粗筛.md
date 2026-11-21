---
title: EXP-DAT-057 前瞻选样粗筛
summary: 新引导候选中，固定模型选样的密集可靠命中低于随机对照。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-057
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 冻结选样后的81点MPB目标覆盖比较
dataset_scope: 512个独立母体的B3 / 0.46开发侧引导后代
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-057_202611211940
---

# EXP-DAT-057 前瞻选样粗筛

在新候选池的 MPB 求解前固定分类器和两组各64次查询，随机组在81点采样下有 **14/64** 个结构覆盖 B3–B4 / 0.46，目标分类选样组有 **4/64** 个；两组选样重叠4个晶胞。[冻结选样](../../../runs/20261121/EXP-DAT-057_202611211940/selection/selection.json) · [粗筛对照](../../../runs/20261121/EXP-DAT-057_202611211940/coarse_comparison.json)

两组粗覆盖候选合计17个不同结构，经密集波矢和分辨率复核，随机组有 **7/64** 个可靠覆盖，目标分类选样组有 **2/64** 个可靠覆盖。[物理对照](../../../runs/20261121/EXP-DAT-057_202611211940/physical_comparison.json) · [逐候选复核](../../../runs/20261121/EXP-DAT-057_202611211940/refinement_results.json)

这组固定分类器没有显示出主动选样优势，与此前回放中留出母系误判较多一致。结果仅代表这一候选族、目标和一次冻结选样，不能推广为所有主动学习策略的结论。下一步需改进训练数据和模型，再以事先冻结的新候选重复比较。
