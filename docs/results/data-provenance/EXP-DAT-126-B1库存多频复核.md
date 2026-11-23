---
title: EXP-DAT-126 B1库存多频复核
summary: 四组历史B1带隙候选经密集复核确认64个稳定开隙。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-126
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 128个历史粗覆盖候选密集MPB复核
dataset_scope: B1–B2四个频率的开发侧历史库存
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-126_202611220820
---

# EXP-DAT-126 B1库存多频复核

历史库存四个频率各选32个不同候选，通过近重复筛查后密集复核，共64个保持 B1–B2 开隙。[筛查记录](../../../runs/20261122/EXP-DAT-126_202611220820/near_summary.json)

| 原粗筛频率 | 候选 | 保持开隙 | 可靠覆盖该频率 |
|---|---:|---:|---:|
| 0.27 | 32 | 17 | 5 |
| 0.29 | 32 | 18 | 5 |
| 0.31 | 32 | 20 | 6 |
| 0.33 | 32 | 9 | 0 |

原候选已用81点标签按目标频率预选，结果不能代表随机结构或生成器命中率；密集采样可能使原粗覆盖消失。[开发集合并审计](../../../runs/20261122/EXP-DAT-125_202611220810/overlay_validation.json) · [实验方案](../../../experiments/research/EXP-DAT-126-B1库存多频续补.md)
