---
title: EXP-DAT-033 富余带对二次复核
summary: 256个旧晶胞扩展复核得到191个稳定正带隙。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-033
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 256个旧频谱预选硬掩膜的M9密集复核
dataset_scope: B1、B4、B8、B9各两个目标的开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-033_202611212110
---

# EXP-DAT-033 富余带对二次复核

四个带对各两个频率组的256个旧频谱预选晶胞完成密集复核，191个保留稳定正带隙，116个可靠覆盖各组目标。分组结果如下；每组分母都是32个预选晶胞。

| 带对 | 目标频率 | 稳定正带隙 | 可靠覆盖 |
|---|---:|---:|---:|
| B1–B2 | 0.29 | 22 | 14 |
| B1–B2 | 0.31 | 21 | 12 |
| B4–B5 | 0.56 | 30 | 23 |
| B4–B5 | 0.58 | 30 | 19 |
| B8–B9 | 0.77 | 24 | 15 |
| B8–B9 | 0.80 | 24 | 12 |
| B9–B10 | 0.82 | 19 | 10 |
| B9–B10 | 0.85 | 21 | 11 |

这些候选按旧频谱预选并排除已知等价掩膜，不是随机样本，也不能代表生成器命中率。合并开发集时按周期平移和 D4 等价去重，目标覆盖需按密集带边及数值不确定度判断。[逐组结果与掩膜](../../../runs/20261121/EXP-DAT-033_202611212110/) · [数据目录](../../../data/catalog.yaml)
