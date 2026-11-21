---
title: EXP-DAT-042 首批冻结评估候选复核
summary: 九带对冻结候选的密集复核和目标频率覆盖。
page_type: evidence
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-042
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 求解前冻结划分的159个独立场掩膜密集MPB复核
dataset_scope: 验证和测试各256个候选，按预登记粗开隙匹配主带对
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-042_202611212300
---

# EXP-DAT-042 首批冻结评估候选复核

首批冻结验证和测试候选中，预先分配的159个结构均完成密集复核；分别有38个和43个保留稳定主带对正带隙。按目标每对10个计算，所有带对的两组均未达标，B3–B4 两组均为0。[带对汇总](../../../runs/20261121/EXP-DAT-042_202611212300/frozen_refined_summary.json)

| 带对 | 验证：稳定正带隙 / 目标10 | 测试：稳定正带隙 / 目标10 |
|---|---:|---:|
| B1–B2 | 3 / 10 | 3 / 10 |
| B2–B3 | 4 / 10 | 7 / 10 |
| B3–B4 | 0 / 10 | 0 / 10 |
| B4–B5 | 6 / 10 | 8 / 10 |
| B5–B6 | 4 / 10 | 7 / 10 |
| B6–B7 | 6 / 10 | 5 / 10 |
| B7–B8 | 5 / 10 | 4 / 10 |
| B8–B9 | 5 / 10 | 5 / 10 |
| B9–B10 | 5 / 10 | 4 / 10 |

按预先固定的九个检查频率，只有测试组B1–B2有1个结构可靠覆盖，其他带对和验证组均为0。此次规则按粗开隙分配，并未优先选择覆盖目标频率的晶胞；后续评估候选需要在新母系和物理求解前冻结频率覆盖选样规则。它不是生成器性能评价。[冻结协议](../../../experiments/research/EXP-DAT-042-冻结独立周期场候选.md)

该次合并使用863个开发结构与这81个保留结构，形成944个去重候选，跨划分精确周期等价和同谱系泄漏由合并程序检查；[40像素近重复筛查](EXP-DAT-045-冻结候选近重复筛查.md)未发现已知匹配。该版本仍是候选集，广义形貌关联、频率覆盖、九对等量和正式物理验收均未完成。[试点配额分配](../../../runs/20261121/EXP-DAT-042_202611212300/mixed_candidate_assignment.json) · [数据目录](../../../data/catalog.yaml)
