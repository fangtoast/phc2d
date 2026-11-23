---
title: EXP-DAT-116 B1 多频库存复核
summary: 历史库存的三个频率组共增加111个经密集复核的B1正带隙结构。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-116
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 三个频率组各64个粗开隙候选密集MPB复核
dataset_scope: 历史库存中排除开发与冻结评估参考后的开发侧候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-116_202611220610
---

# EXP-DAT-116 B1 多频库存复核

三个频率组各64个粗开隙晶胞经密集 MPB 复核，分别确认35、36、40个稳定正带隙，共111个不同结构。全部已合并入开发集，使 B1–B2 认证数从363增至474。[合并核验](../../../runs/20261122/EXP-DAT-116_202611220610/overlay_validation.json) · [0.28组](../../../runs/20261122/EXP-DAT-116_202611220610/b1_0_280_refinement_results.json) · [0.30组](../../../runs/20261122/EXP-DAT-116_202611220610/b1_0_300_refinement_results.json) · [0.32组](../../../runs/20261122/EXP-DAT-116_202611220610/b1_0_320_refinement_results.json)

| 粗筛目标频率 | 密集复核候选 | 保留正带隙 | 可靠覆盖该目标 |
|---|---:|---:|---:|
| 0.28 | 64 | 35 | 14 |
| 0.30 | 64 | 36 | 15 |
| 0.32 | 64 | 40 | 14 |

合并后的整个开发集分别有73、138、75个结构可靠覆盖0.28、0.30、0.32。统计为开发侧频率覆盖，不代表独立测试集或生成器命中率；记录母系不等同于独立形貌族。[逐频率统计](../../../runs/20261122/EXP-DAT-116_202611220610/development_frequency_profile.json) · [实验方案](../../../experiments/research/EXP-DAT-116-B1多频库存复核.md)
