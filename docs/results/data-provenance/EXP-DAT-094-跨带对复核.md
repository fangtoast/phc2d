---
title: EXP-DAT-094 跨带对复核
summary: 复核既有 B5/B6 候选在其他带对的开隙。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-094
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 四个带对的193个候选密集复核
dataset_scope: EXP-DAT-067 已粗算且筛重后的开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-094_202611220230
---

# EXP-DAT-094 跨带对复核

复用既有候选的全带边后，四个带对的193个候选已完成密集复核，共有148个稳定开隙结构。[实验方案](../../../experiments/research/EXP-DAT-094-B5B6候选其他带对复核.md)

| 带对 | 复核候选 | 稳定开隙 | 可靠覆盖参考频率 |
|---|---:|---:|---:|
| B4–B5 | 64 | 56 | 0.57：6 |
| B7–B8 | 30 | 22 | 0.57：0 |
| B8–B9 | 54 | 42 | 0.78：2 |
| B9–B10 | 45 | 28 | 0.83：2 |

候选先按已有81点带边粗筛并固定，再按母系与几何筛重；该批没有筛重隔离。目标命中按带边不确定度收紧的区间判定。表中比例不能代表随机结构或生成器命中率。[筛重记录](../../../runs/20261122/EXP-DAT-094_202611220230/near_summary.json) · [B4复核](../../../runs/20261122/EXP-DAT-094_202611220230/b4_refined_results.json) · [B7复核](../../../runs/20261122/EXP-DAT-094_202611220230/b7_refined_results.json) · [B8复核](../../../runs/20261122/EXP-DAT-094_202611220230/b8_refined_results.json) · [B9复核](../../../runs/20261122/EXP-DAT-094_202611220230/b9_refined_results.json)
