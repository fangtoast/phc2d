---
title: EXP-DAT-104 B7 频率选样回放
summary: 比较 B7 两个频率的条件选样、随机选样与频率切换。
page_type: evidence
status: draft
audience: 主动学习与数据研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-104
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 两个频率、三种子、两策略各三轮64次查询的已有81点标签回放
dataset_scope: EXP-DAT-064与EXP-DAT-101的2043个开发晶胞
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-104_202611220410
---

# EXP-DAT-104 B7 频率选样回放

在相同候选池和每种子192次查询预算下，B7 / 0.57 的目标选样三个种子分别找到30、39、39个粗覆盖，随机组为16、16、14个；0.56的优势不一致。下表为三轮累计粗覆盖数。[逐轮对照](../../../runs/20261122/EXP-DAT-104_202611220410/comparison.json)

| 目标频率 | 目标选样，三个种子 | 随机选样，三个种子 |
|---|---|---|
| 0.56 | 41、47、51 | 49、44、34 |
| 0.57 | 30、39、39 | 16、16、14 |

第一轮中，同一种子的两频率组使用完全相同的带边预测；从0.56切到0.57后，每组64个选中结构分别改变12、21、28个，说明频率影响了选样。第一轮0.57粗覆盖分别为3、6、6个，随机为4、4、3个。[频率切换核查](../../../runs/20261122/EXP-DAT-104_202611220410/frequency_switch_diagnostics.json)

两批候选均为 B7 / 0.57 物理引导的开发晶胞，记录母系不跨初始训练、候选和验证划分。回放方案在粗标签产生后制定，结果不证明新候选池或生成器的筛选前命中率；需在新母体上固定同一模型、两个目标和随机基线，先冻结选样再用 MPB 比较。[划分和正例数](../../../runs/20261122/EXP-DAT-104_202611220410/data/manifest.json) · [实验方案](../../../experiments/research/EXP-DAT-104-B7频率主动选样回放.md)
