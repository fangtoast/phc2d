---
title: EXP-DAT-103 B5 独立候选粗筛
summary: 在新候选池比较固定模型的 B5 频率选样与随机选样。
page_type: evidence
status: draft
audience: 主动学习与数据研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-103
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 三组各64次、并集164个候选的81点 MPB
dataset_scope: 512个新生成并筛重的 B5 开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-103_202611220400
---

# EXP-DAT-103 B5 独立候选粗筛

在新候选池上，0.64条件组选出7个粗覆盖0.64的结构，随机组为1个；0.66条件组粗覆盖0.66为3个，随机组为2个。0.64条件组也粗覆盖6个0.66，频率切换效果需要结合复核与更多候选池判断。13个不同粗覆盖候选正在密集复核。[逐候选粗算](../../../runs/20261122/EXP-DAT-103_202611220400/coarse_summary.json)

| 选样组 | 查询 | B5 粗开隙 | 粗覆盖0.64 | 粗覆盖0.66 |
|---|---:|---:|---:|---:|
| 0.64条件 | 64 | 22 | 7 | 6 |
| 0.66条件 | 64 | 15 | 2 | 3 |
| 随机 | 64 | 16 | 1 | 2 |

512个候选来自独立母体和两种固定 PWE 引导；模型、两个条件组及随机组在本批物理标签产生前固定，三组并集164个。模型与策略是在观察 EXP-DAT-102 回放后确定的，候选池也受物理引导分布限制；该批不是生成器命中率或全域泛化验证。[选样记录](../../../runs/20261122/EXP-DAT-103_202611220400/selection/selection.json) · [实验方案](../../../experiments/research/EXP-DAT-103-B5独立候选主动选样.md)
