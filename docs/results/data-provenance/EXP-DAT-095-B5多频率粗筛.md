---
title: EXP-DAT-095 B5 多频率粗筛
summary: 四个固定目标频率的独立母体候选的首轮 MPB 粗筛。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-095
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 1024个候选的81点 MPB及203个粗开隙候选密集复核
dataset_scope: 四个固定 PWE 频率引导的独立开发母体
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-095_202611220240
---

# EXP-DAT-095 B5 多频率粗筛

1,024个独立母体后代在81点 MPB 上有203个 B5–B6 粗开隙；密集复核后有114个稳定开隙，其中18个可靠覆盖各自引导频率。[密集复核](../../../runs/20261122/EXP-DAT-095_202611220240/dense_comparison.json)[逐候选结果](../../../runs/20261122/EXP-DAT-095_202611220240/coarse_summary.json)

| 引导频率 | 候选数 | 粗开隙 | 粗覆盖本组频率 | 稳定开隙 | 可靠覆盖本组频率 |
|---|---:|---:|---:|---:|---:|
| 0.62 | 256 | 67 | 5 | 39 | 2 |
| 0.64 | 256 | 36 | 7 | 24 | 6 |
| 0.66 | 256 | 48 | 8 | 28 | 8 |
| 0.68 | 256 | 52 | 3 | 23 | 2 |

母体和后代先后与已有结构、在算候选及冻结评估结构做近重复筛查，两次均没有隔离候选。81个后代接近各自母体，这不等于81个独立形貌族；记录母系也不能证明形貌独立性。各组基于 PWE 引导形成，覆盖比例不代表生成器的命中率。[实验方案](../../../experiments/research/EXP-DAT-095-B5多频率独立场补样.md) · [筛查结果](../../../runs/20261122/EXP-DAT-095_202611220240/child_near_summary.json)
