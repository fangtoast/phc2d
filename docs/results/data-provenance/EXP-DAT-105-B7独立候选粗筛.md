---
title: EXP-DAT-105 B7 独立候选粗筛
summary: 在新候选池比较固定模型的 B7 双频选样与随机选样。
page_type: evidence
status: draft
audience: 主动学习与数据研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-105
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 三组各64次、并集136个候选的81点 MPB
dataset_scope: 511个新生成并筛重的 B7 开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-105_202611220420
---

# EXP-DAT-105 B7 独立候选粗筛

在新候选池上，0.56条件组粗覆盖0.56为10/64、随机组为4/64；0.57条件组粗覆盖0.57为3/64、随机组为1/64。18个不同粗覆盖候选正在密集复核。[逐候选粗算](../../../runs/20261122/EXP-DAT-105_202611220420/coarse_summary.json)

| 选样组 | 查询 | B7 粗开隙 | 粗覆盖0.56 | 粗覆盖0.57 |
|---|---:|---:|---:|---:|
| 0.56条件 | 64 | 31 | 10 | 2 |
| 0.57条件 | 64 | 30 | 8 | 3 |
| 随机 | 64 | 22 | 4 | 1 |

512个独立母体后代中1个与已有参考过近被隔离。两个条件组对511个剩余候选使用同一批模型预测，切换频率后各组64个结构中有19个不同；三组并集136个。模型与名单均在本批 MPB 标签产生前固定，模型是在观察回放后选定，候选又来自固定 PWE 引导分布；该结果不能代表生成器筛选前命中率或其他几何族。[固定选样](../../../runs/20261122/EXP-DAT-105_202611220420/selection/selection.json) · [实验方案](../../../experiments/research/EXP-DAT-105-B7独立候选主动选样.md)
