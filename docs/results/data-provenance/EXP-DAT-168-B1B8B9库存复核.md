---
title: EXP-DAT-168 B1B8B9库存复核
summary: 160个历史粗开隙候选复核后，B1、B8、B9分别保留27、48、40个稳定开隙。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-168
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 160个历史开发侧粗开隙候选的密集波矢及空间分辨率复核
dataset_scope: B1、B8与B9历史开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-168_202611230100
---

# EXP-DAT-168 B1B8B9库存复核

从历史粗频谱中为 B1、B8、B9 各选64个候选，周期对称近重复检查隔离32个。剩余160个经 M9 密集波矢和分辨率复核，115个保留稳定开隙；已纳入[混合集v40并库审计](EXP-DAT-162-混合集v40审计.md)。[选样来源](../../../runs/20261123/EXP-DAT-168_202611230100/source_evidence.json) · [近重复检查](../../../runs/20261123/EXP-DAT-168_202611230100/near_summary.json) · [密集复核](../../../runs/20261123/EXP-DAT-168_202611230100/dense_comparison.json)

| 带对 | 筛重后候选 | 稳定开隙 | 可靠覆盖各自粗带隙中心 |
|---|---:|---:|---:|
| B1–B2 | 50 | 27 | 15 |
| B8–B9 | 57 | 48 | 43 |
| B9–B10 | 53 | 40 | 33 |

各结构的粗带隙中心各不相同；最后一列不是同一目标频率的命中率。候选来自已有粗标签预选，不代表随机结构或生成器筛选前命中率。最终去重、跨划分隔离、频率覆盖与各带对数量以合并审计为准。[实验方案](../../../experiments/research/EXP-DAT-168-B1B8B9库存续补.md)
