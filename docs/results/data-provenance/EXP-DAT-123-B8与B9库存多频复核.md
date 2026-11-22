---
title: EXP-DAT-123 B8与B9库存多频复核
summary: 六组历史库存粗开隙候选共确认57个高阶稳定开隙结构。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-123
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 96个历史粗开隙候选密集MPB复核
dataset_scope: B8与B9六个目标频率的开发侧库存
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-123_202611220750
---

# EXP-DAT-123 B8与B9库存多频复核

历史库存按六个带对和频率组各选16个不同候选，筛查已用、并行和冻结评估参考后密集复核，共确认57个稳定开隙：B8有33个，B9有24个。[筛重记录](../../../runs/20261122/EXP-DAT-123_202611220750/restricted_near_summary.json) · [历史冻结池补充筛查](../../../runs/20261122/EXP-DAT-123_202611220750/additional_near_summary.json)

| 带对及原粗筛频率 | 候选 | 稳定开隙 | 可靠覆盖该频率 |
|---|---:|---:|---:|
| B8 / 0.76 | 16 | 11 | 3 |
| B8 / 0.80 | 16 | 10 | 4 |
| B8 / 0.84 | 16 | 12 | 6 |
| B9 / 0.78 | 16 | 7 | 4 |
| B9 / 0.82 | 16 | 11 | 3 |
| B9 / 0.86 | 16 | 6 | 3 |

原始库存经过81点正带隙与目标频率预选，结果不代表随机几何或生成器的命中率；密集复核后目标可能不再覆盖。参考库最初包含源库存造成自匹配，修正参考及补充冻结池审计均保留；本次通过筛查的结构为开发侧候选，不构成独立测试。[实验方案及筛查口径](../../../experiments/research/EXP-DAT-123-B8与B9库存多频复核.md)
