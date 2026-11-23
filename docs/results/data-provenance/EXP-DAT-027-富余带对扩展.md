---
title: EXP-DAT-027 富余带对扩展
summary: 四个带对的256个预选旧晶胞完成硬掩膜密集复核。
page_type: evidence
status: draft
audience: 数据与逆向设计研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-027
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 256个历史标签预选开发晶胞的M9密集MPB复核
dataset_scope: B1、B4、B8、B9的旧库晶胞
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-027_202611211940
---

# EXP-DAT-027 富余带对扩展

256个历史频谱预选的开发晶胞完成硬掩膜密集MPB复核，**190个保留稳定正带隙，107个可靠覆盖各自目标频率**。这批样本不与此前已选清单周期等价，按带对贡献开发样本。

| 带对 | 目标频率 | 候选 | 稳定正带隙 | 可靠覆盖目标 |
|---|---:|---:|---:|---:|
| B1–B2 | 0.29 | 32 | 24 | 12 |
| B1–B2 | 0.31 | 32 | 20 | 9 |
| B4–B5 | 0.56 | 32 | 26 | 18 |
| B4–B5 | 0.58 | 32 | 31 | 24 |
| B8–B9 | 0.77 | 32 | 22 | 12 |
| B8–B9 | 0.80 | 32 | 23 | 14 |
| B9–B10 | 0.82 | 32 | 21 | 9 |
| B9–B10 | 0.85 | 32 | 23 | 9 |

候选依据旧频谱预选，其保留率不能解释为随机结构或生成器命中率。各组[复核与输入清单](../../../runs/20261121/EXP-DAT-027_202611211940/)保留谱线、数值门和身份；这些样本均是开发侧，不能充作独立盲测。下一批EXP-DAT-033继续扩大覆盖，并需冻结未参与开发的测试母系。
