---
title: EXP-DAT-127 B8频率主动选样回放
summary: 已有81点标签回放中，B8目标频率选样在三个种子上超过同预算随机选样。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-127
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 两个频率、三个训练种子、各三轮每轮64次历史标签查询
dataset_scope: EXP-DAT-089与EXP-DAT-120开发侧历史候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-127_202611220830
---

# EXP-DAT-127 B8频率主动选样回放

在同一历史候选池和每个种子192次查询的预算下，B8–B9目标频率选样的三个种子均比随机选样找到更多对应频率的81点粗覆盖结构。该结果支持继续开展独立候选池前瞻对照，不能直接当作新结构生成或密集MPB复核后的收益。[逐轮结果](../../../runs/20261122/EXP-DAT-127_202611220830/comparison.json)

| 目标频率 | 目标选样命中，三个种子 | 随机选样命中，三个种子 | 每种子查询数 |
|---|---|---|---:|
| 0.80 | 4、6、5 | 0、0、3 | 192 |
| 0.84 | 7、7、8 | 2、1、0 | 192 |

候选共2521个，按记录的母系划分为初始训练1260、查询池882、验证379；查询池中81点标签覆盖0.80和0.84的分别只有8个和10个。三个种子使用同一划分和候选池，故不是三个独立数据集；随机对照在两个目标下复用同一随机序列。模型为预测带边的ConvNeXt，每轮以新增标签重新训练，目标选样与随机选样均为三轮、每轮64个。[数据来源和划分](../../../runs/20261122/EXP-DAT-127_202611220830/data/manifest.json) · [实验方案](../../../experiments/research/EXP-DAT-127-B8频率主动选样回放.md)

标签来自已有81点 MPB，候选池包含历史筛选与物理引导偏差，且粗覆盖可能因更密采样消失。下一步应在冻结选样规则后，对新的独立母体候选池进行同预算随机对照，并用更密全布里渊区采样复核目标覆盖。该回放不代表条件生成器筛选前命中率。
