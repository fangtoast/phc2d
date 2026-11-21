---
title: EXP-DAT-077 B5 与 B6 库存续采结果
summary: 记录四组历史库存候选的密集 MPB 开隙留存。
page_type: evidence
status: draft
audience: 数据与生成式逆向研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-077
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 96个历史候选的密集 MPB
dataset_scope: 历史库存开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-077_202611212320
---

# EXP-DAT-077 B5 与 B6 库存续采结果

96个历史候选中，50个保留数值稳定的正带隙，7个可靠覆盖各自目标；它们作为不同开发晶胞，与既有结构重新去重后入库。

| 带对 / 目标频率 | 复核数 | 稳定开隙 | 可靠覆盖目标 |
|---|---:|---:|---:|
| B5–B6 / 0.62 | 24 | 9 | 2 |
| B5–B6 / 0.68 | 24 | 10 | 1 |
| B6–B7 / 0.64 | 24 | 18 | 1 |
| B6–B7 / 0.72 | 24 | 13 | 3 |

候选按旧频谱预选，允许目标距旧带隙最多0.01；因此留存率不是随机结构或生成器命中率。[B5 / 0.62](../../../runs/20261121/EXP-DAT-077_202611212320/b5_0_620_refined_results.json) · [B5 / 0.68](../../../runs/20261121/EXP-DAT-077_202611212320/b5_0_680_refined_results.json) · [B6 / 0.64](../../../runs/20261121/EXP-DAT-077_202611212320/b6_0_640_refined_results.json) · [B6 / 0.72](../../../runs/20261121/EXP-DAT-077_202611212320/b6_0_720_refined_results.json)
