---
title: EXP-DAT-129 B9多频库存复核
summary: 四组历史B9带隙候选经密集复核确认79个稳定开隙。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-129
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 128个历史粗覆盖候选密集MPB复核
dataset_scope: B9–B10四个频率的开发侧历史库存
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-129_202611220850
---

# EXP-DAT-129 B9多频库存复核

历史库存四个频率各选32个不同候选，通过近重复筛查后密集复核，共79个保持 B9–B10 开隙。[筛查记录](../../../runs/20261122/EXP-DAT-129_202611220850/near_summary.json)

| 原粗筛频率 | 候选 | 保持开隙 | 可靠覆盖该频率 |
|---|---:|---:|---:|
| 0.76 | 32 | 21 | 10 |
| 0.80 | 32 | 14 | 8 |
| 0.84 | 32 | 23 | 10 |
| 0.88 | 32 | 21 | 14 |

这些候选已用81点标签按目标频率预选，结果不能代表随机结构或生成器命中率；密集采样可能使原粗覆盖消失。[开发集合并审计](../../../runs/20261122/EXP-DAT-129_202611220850/overlay_validation.json) · [实验方案](../../../experiments/research/EXP-DAT-129-B9多频历史库存复核.md)
