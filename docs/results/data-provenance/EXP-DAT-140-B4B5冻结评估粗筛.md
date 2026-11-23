---
title: EXP-DAT-140 B4B5冻结评估粗筛
summary: B4、B5冻结候选密集复核得到158个稳定开隙晶胞。
page_type: evidence
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-140
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 1024个冻结后代81点MPB及220个密集复核候选
dataset_scope: B4、B5验证与测试独立母体
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-140_202611221040
---

# EXP-DAT-140 B4B5冻结评估粗筛

验证和测试各512个冻结后代完成81点 MPB；按事先固定顺序，每组最多64个粗开隙结构，共220个完成密集复核，158个保持开隙。[分组和选样](../../../runs/20261122/EXP-DAT-140_202611221040/refine_inputs/manifest.json) · [划分核验](../../../runs/20261122/EXP-DAT-140_202611221040/evaluation_split_validation.json)

| 带对及目标 | 划分 | 候选 | 粗开隙 | 全组粗覆盖目标 | 复核数 | 保持开隙 | 可靠覆盖目标 |
|---|---|---:|---:|---:|---:|---:|---:|
| B4 / 0.57 | 验证 | 256 | 137 | 18 | 64 | 48 | 6 |
| B4 / 0.57 | 测试 | 256 | 145 | 23 | 64 | 46 | 6 |
| B5 / 0.64 | 验证 | 256 | 36 | 4 | 36 | 25 | 4 |
| B5 / 0.64 | 测试 | 256 | 56 | 5 | 56 | 39 | 3 |

162个后代在阈值内与自身母体相近并按预定规则保留；其他需要隔离的匹配为零。158个开隙结构与现有开发集和旧评估集的精确掩膜及记录母系均无交叉。粗覆盖针对整组统计，复核按粗开隙而非目标覆盖优先；未复核结构的最终情况未知。测试母体和后代保持冻结。[后代筛查](../../../runs/20261122/EXP-DAT-140_202611221040/child_near_summary.json)
