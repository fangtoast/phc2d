---
title: EXP-DAT-011与014 B3晶胞提案结果
summary: 母体偏移及周期形变产生的7个粗标命中中，3个经密采样覆盖0.49。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-011
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 60个开发候选的M9粗标与7个粗标命中的密采样
dataset_scope: 存量母体偏移、独立周期场和后续周期变形
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-011_202611211510
  - runs/20261121/EXP-DAT-014_202611211600
---

# EXP-DAT-011与014 B3晶胞提案结果

两批共60个开发候选均完成M9硬掩膜81点MPB。B3–B4 / 0.46 没有粗标命中，0.49有7个。对这7个独立掩膜做r128的9、17、25、33网格与局部细化，并核查r160和r192后，**3个覆盖0.49，来自2条母结构谱系**。另2个晶胞有数值稳定的B3正带隙，但不覆盖0.49。[第一批密采样](../../../runs/20261121/EXP-DAT-011_202611211510/refinement_results.json) · [第二批密采样](../../../runs/20261121/EXP-DAT-014_202611211600/refinement_results.json)

| 提案 | 粗标候选 | 0.46粗标命中 | 0.49粗标命中 | 0.49密采样命中 |
|---|---:|---:|---:|---:|
| 不同母体的周期边界偏移 | 16 | 0 | 2 | 1 |
| 独立周期随机场 | 16 | 0 | 0 | 0 |
| 既有偏移结构的周期位移 | 28 | 0 | 5 | 2 |

第一批唯一覆盖0.49的晶胞来自 F50 的母体行8671，带边为 **0.48576668–0.49115750**。在WSL `meep_env` 对r128的两个已定位带边波矢重算，两个频率与M9相同。[WSL固定点检查](../../../runs/20261121/EXP-DAT-011_202611211510/wsl_cross_check/results.json) · [两批正带隙晶胞记录](../../../data/catalog.yaml)

此结果支持继续在多个母体附近探索0.49，同时需要改进0.46的候选提案。统计样本为开发选样，不代表自然随机结构池的命中率。保留未命中频谱用于后续带边学习和选样诊断。
