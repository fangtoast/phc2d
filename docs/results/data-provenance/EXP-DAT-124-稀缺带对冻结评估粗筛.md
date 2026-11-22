---
title: EXP-DAT-124 稀缺带对冻结评估粗筛
summary: B5、B8、B9 冻结评估候选经密集复核确认184个稳定开隙。
page_type: evidence
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-124
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 1536个冻结后代81点MPB及344个密集复核粗开隙候选
dataset_scope: B5、B8、B9固定引导的验证与测试母体
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-124_202611220800
---

# EXP-DAT-124 稀缺带对冻结评估粗筛

验证与测试各768个冻结母体后代通过筛查并完成81点 MPB；按预先固定顺序、每组最多64个粗开隙结构，选出的344个经密集复核有184个保持开隙。精确结构和规范化母系与既有开发及评估数据无重合。[划分与选样](../../../runs/20261122/EXP-DAT-124_202611220800/refine_inputs/manifest.json) · [复核及划分检查](../../../runs/20261122/EXP-DAT-124_202611220800/evaluation_split_validation.json)

| 带对及目标 | 划分 | 候选 | 粗开隙 | 粗覆盖目标 | 密集复核数 |
|---|---|---:|---:|---:|---:|
| B5 / 0.64 | 验证 | 256 | 55 | 8 | 55 |
| B5 / 0.64 | 测试 | 256 | 54 | 6 | 54 |
| B8 / 0.80 | 验证 | 256 | 71 | 3 | 64 |
| B8 / 0.80 | 测试 | 256 | 70 | 1 | 64 |
| B9 / 0.82 | 验证 | 256 | 51 | 1 | 51 |
| B9 / 0.82 | 测试 | 256 | 56 | 2 | 56 |

| 带对及目标 | 划分 | 密集复核 | 保持开隙 | 可靠覆盖目标 |
|---|---|---:|---:|---:|
| B5 / 0.64 | 验证 | 55 | 36 | 8 |
| B5 / 0.64 | 测试 | 54 | 33 | 4 |
| B8 / 0.80 | 验证 | 64 | 39 | 2 |
| B8 / 0.80 | 测试 | 64 | 32 | 0 |
| B9 / 0.82 | 验证 | 51 | 20 | 1 |
| B9 / 0.82 | 测试 | 56 | 24 | 0 |

粗覆盖是对整组候选统计，复核按粗开隙而非目标覆盖优先；未被选中的候选没有密集复核。上述不是随机几何或生成器筛选前命中率。测试母体和后代保留冻结身份，不参与训练与参数调节。[后代筛查](../../../runs/20261122/EXP-DAT-124_202611220800/child_near_summary.json) · [实验方案](../../../experiments/research/EXP-DAT-124-稀缺带对冻结评估补样.md)
