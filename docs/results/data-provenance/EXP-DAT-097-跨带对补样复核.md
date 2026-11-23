---
title: EXP-DAT-097 跨带对补样复核
summary: 复用 B5 候选粗频谱补充六个带对的密集复核结果。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-097
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 六个带对244个候选的密集 MPB 复核
dataset_scope: EXP-DAT-095 非 B5 粗开隙候选的定向补样
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-097_202611220300
---

# EXP-DAT-097 跨带对补样复核

复用 EXP-DAT-095 已有粗带边，244个候选经近重复筛查后全部进入密集复核，**194个稳定开隙**。这些候选按已有粗频谱定向选取，不表示随机采样或生成器的命中率。[逐组复核](../../../runs/20261122/EXP-DAT-097_202611220300/dense_comparison.json)

| 带对 | 复核候选 | 稳定开隙 | 可靠覆盖参考频率 |
|---|---:|---:|---:|
| B1–B2 | 35 | 19 | 0.30：5 |
| B4–B5 | 64 | 61 | 0.57：21 |
| B6–B7 | 10 | 9 | 0.67：0 |
| B7–B8 | 20 | 11 | 0.57：0 |
| B8–B9 | 51 | 37 | 0.78：3 |
| B9–B10 | 64 | 57 | 0.83：4 |

每个晶胞只分配一个带对；优先级、粗开隙阈值及参考频率的排序是在观察源批粗标签后确定。选出的样本与现有开发集、冻结评估结构和在算候选的近重复筛查未发现需隔离的匹配。[实验方案](../../../experiments/research/EXP-DAT-097-B5候选跨带对补样.md) · [筛重记录](../../../runs/20261122/EXP-DAT-097_202611220300/near_summary.json)
