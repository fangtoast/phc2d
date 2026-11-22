---
title: EXP-DAT-118 B6 扩充标签频率选样回放
summary: 扩充开发侧标签后，B6 目标频率回放选样在三个种子下超过随机组。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-118
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 已有81点 MPB标签的三个种子、三轮选样回放
dataset_scope: EXP-DAT-089与EXP-DAT-115开发侧候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-118_202611220700
---

# EXP-DAT-118 B6 扩充标签频率选样回放

合并已有开发侧粗带边与 EXP-DAT-115 的1,024个完整粗算标签，共2,521个不同候选；按记录母系划分初始训练1,260、查询池882、验证379个。两个目标频率分别使用三个随机种子、三轮、每轮64次查询，目标选样的累计粗覆盖均高于同种子随机选样。[数据与划分](../../../runs/20261122/EXP-DAT-118_202611220700/data/manifest.json) · [逐轮对照](../../../runs/20261122/EXP-DAT-118_202611220700/comparison.json)

| B6–B7 目标频率 | 目标选样：三个种子累计命中 | 随机选样：三个种子累计命中 |
|---|---|---|
| 0.65 | 17、16、15 | 4、7、6 |
| 0.67 | 8、10、8 | 2、4、6 |

每个数字对应192次查询，命中只表示已有81点 MPB标签的粗带隙包含目标频率。候选来自历史选择及物理引导分布，记录母系不等同于独立形貌族；这是回放，不能证明独立新候选上的优势或实际节省的求解成本。下一步固定预先登记的模型、预算和随机基线，在未查询的新母体上前瞻比较并对粗覆盖候选做密集复核。[实验方案](../../../experiments/research/EXP-DAT-118-B6扩充标签频率选样回放.md)
