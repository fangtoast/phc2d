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
evidence_scope: 三组各64次、并集136个候选粗算，18个目标粗覆盖候选密集复核
dataset_scope: 511个新生成并筛重的 B7 开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-105_202611220420
---

# EXP-DAT-105 B7 独立候选粗筛

在新候选池上，三组各选64个结构；对粗覆盖0.56或0.57的18个不同候选做密集复核后，15个稳定开隙。0.56条件组确认5个可靠覆盖0.56、随机组确认1个；0.57条件组确认2个可靠覆盖0.57、随机组确认0个。其他候选未全部密集复核，而高分辨率下带边可能跨过目标频率，因此这些是当前筛选流程确认的命中数，不能视为对全部64个晶胞的完整密集统计。[密集复核](../../../runs/20261122/EXP-DAT-105_202611220420/dense_comparison.json) · [逐候选粗算](../../../runs/20261122/EXP-DAT-105_202611220420/coarse_summary.json)

| 选样组 | 查询 | B7 粗开隙 | 粗覆盖0.56 | 粗覆盖0.57 |
|---|---:|---:|---:|---:|
| 0.56条件 | 64 | 31 | 10 | 2 |
| 0.57条件 | 64 | 30 | 8 | 3 |
| 随机 | 64 | 22 | 4 | 1 |

512个独立母体后代中1个与已有参考过近被隔离。两个条件组对511个剩余候选使用同一批模型预测，切换频率后各组64个结构中有19个不同；三组并集136个。模型与名单均在本批 MPB 标签产生前固定，模型是在观察回放后选定，候选又来自固定 PWE 引导分布；该结果不能代表生成器筛选前命中率或其他几何族。[固定选样](../../../runs/20261122/EXP-DAT-105_202611220420/selection/selection.json) · [实验方案](../../../experiments/research/EXP-DAT-105-B7独立候选主动选样.md)
