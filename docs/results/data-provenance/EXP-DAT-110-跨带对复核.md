---
title: EXP-DAT-110 跨带对复核
summary: 复用 B5 候选粗频谱补充六个带对的密集复核结果。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-110
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 137个跨带对粗开隙候选的密集 MPB复核
dataset_scope: EXP-DAT-108来源的开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-110_202611220510
---

# EXP-DAT-110 跨带对复核

对 B5 候选中分配给其他带对的137个不同晶胞进行密集复核，108个稳定开隙。近重复检查没有隔离候选。[复核结果](../../../runs/20261122/EXP-DAT-110_202611220510/dense_comparison.json) · [筛重结果](../../../runs/20261122/EXP-DAT-110_202611220510/near_summary.json)

| 带对 | 复核候选 | 稳定开隙 | 参考频率 | 可靠覆盖 |
|---|---:|---:|---:|---:|
| B1–B2 | 13 | 7 | 0.30 | 1 |
| B4–B5 | 64 | 56 | 0.57 | 12 |
| B6–B7 | 1 | 0 | 0.67 | 0 |
| B7–B8 | 8 | 6 | 0.57 | 0 |
| B8–B9 | 19 | 16 | 0.78 | 0 |
| B9–B10 | 32 | 23 | 0.83 | 2 |

候选来自已物理引导的开发池，按粗带隙、目标频率与带对优先级选出；通过率不能代表随机晶胞或生成器的命中率。[实验方案](../../../experiments/research/EXP-DAT-110-B5剩余候选跨带对复核.md)
