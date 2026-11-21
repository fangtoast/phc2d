---
title: EXP-DAT-072 B5 与 B6 库存复核
summary: 多频率旧标签预选晶胞的密集 MPB 留存与目标覆盖。
page_type: evidence
status: draft
audience: 数据与生成式逆向研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-072
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 88个历史候选的密集 MPB
dataset_scope: 历史正带隙库存开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-072_202611212210
---

# EXP-DAT-072 B5 与 B6 库存复核

88个候选完成密集 MPB 后，46个保留数值稳定的正带隙，7个可靠覆盖对应目标频率；其中 B5 保留19个开隙、1个目标命中，B6 保留27个开隙、6个目标命中。[候选清单和筛查](../../../runs/20261121/EXP-DAT-072_202611212210/near_summary.json)

| 带对 | 目标频率 | 复核数 | 稳定开隙 | 可靠覆盖目标 |
|---|---:|---:|---:|---:|
| B5–B6 | 0.60 / 0.62 / 0.64 / 0.66 / 0.68 | 各8 | 3 / 5 / 3 / 6 / 2 | 0 / 1 / 0 / 0 / 0 |
| B6–B7 | 0.62 / 0.64 / 0.66 / 0.68 / 0.70 / 0.72 | 各8 | 7 / 5 / 3 / 5 / 3 / 4 | 1 / 2 / 1 / 0 / 1 / 1 |

筛选时允许目标频率距旧带隙最多0.01，因此旧标签并不保证目标覆盖；硬掩膜密集复核也会改变带边。上述数字是预选库存的留存，不是随机生成器命中率。稳定正带隙结构纳入开发集，未达到目标的计算结果保留以支持后续分析。[逐组复核结果](../../../runs/20261121/EXP-DAT-072_202611212210/)
