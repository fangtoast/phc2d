---
title: EXP-DAT-102 B5 频率选样回放
summary: 在合并开发候选上比较 B5 目标频率选样和随机选样。
page_type: evidence
status: draft
audience: 主动学习与数据研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-102
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 两个频率、三种子、两策略各三轮64次查询的已有81点标签回放
dataset_scope: EXP-DAT-089与EXP-DAT-095的2521个开发晶胞
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-102_202611220350
---

# EXP-DAT-102 B5 频率选样回放

在相同候选池和每种子192次查询预算下，B5 / 0.64 的目标选样相对随机没有一致优势；0.66的三个目标选样结果高于或等于对应随机种子，但单个种子存在平局。表中为各频率各三个种子的**三轮累计粗覆盖数**。[逐轮对照](../../../runs/20261122/EXP-DAT-102_202611220350/comparison.json)

| 目标频率 | 目标选样，三个种子 | 随机选样，三个种子 |
|---|---|---|
| 0.64 | 5、5、3 | 3、5、4 |
| 0.66 | 7、7、8 | 1、7、3 |

第一轮64次查询中，0.64目标组为1、2、1，随机组为1、1、0；0.66目标组为2、2、2，随机组为1、3、0。候选池仅有12个0.64和14个0.66粗覆盖正例，小样本波动明显。[划分及正例数](../../../runs/20261122/EXP-DAT-102_202611220350/data/manifest.json)

2521个开发结构按记录母系划分，模型只使用初始标签及每轮已查询标签；源数据含历史选样和物理引导偏置，划分与方案在既有标签形成后确定。该结果是81点标签回放，不证明全新候选上的效率、密集 MPB 通过率或生成器筛选前命中率。下一步应固定模型与策略，在未计算过 MPB 的独立母体池对照随机选样。[实验方案](../../../experiments/research/EXP-DAT-102-B5频率主动选样回放.md)
