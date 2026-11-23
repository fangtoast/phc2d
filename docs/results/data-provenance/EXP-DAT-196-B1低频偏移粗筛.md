---
title: EXP-DAT-196 B1低频偏移粗筛
summary: 32个低频母体的256个偏移候选在81点粗筛中均未覆盖0.23。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-196
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 256个低频B1周期偏移候选81点MPB粗筛
dataset_scope: 32个库存母体及其预设边界偏移
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-196_202611232200
---

<!--
  Coarse MPB screening of low-frequency periodic offsets.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-196 B1低频偏移粗筛

32个低频 B1–B2 库存母体及其预设周期材料边界偏移形成256个候选；全部完成81点 MPB 粗筛，**没有候选的 B1–B2 粗带隙覆盖0.23**。最接近目标的16个粗阴性经密集复核均未保留稳定带隙，也没有可靠目标命中；其余粗阴性没有密集复核，不能推断0.23物理上不可实现。[粗结果](../../../runs/20261123/EXP-DAT-196_202611232200/coarse_by_offset.json) · [密集复核](../../../runs/20261123/EXP-DAT-196_202611232200/dense_comparison.json)

| 高介电材料边界偏移，像素 | 候选数 | 81点 B1–B2 粗开隙 | 粗覆盖0.23 |
|---|---:|---:|---:|
| −2 | 32 | 32 | 0 |
| −1 | 32 | 32 | 0 |
| 0 | 32 | 32 | 0 |
| +1 | 32 | 10 | 0 |
| +2 | 32 | 2 | 0 |
| +3、+4、+5 | 各32 | 各0 | 各0 |

正偏移扩张高介电材料；在本批中扩张往往使已有 B1 粗带隙闭合。256个候选在计算前与 v51 候选库及冻结评估池通过1%周期对称近重复筛查，并保留32个母系。这是特定母体和离散偏移的探索，不是针对任意结构的规律。[筛查](../../../runs/20261123/EXP-DAT-196_202611232200/near_summary.json) · [实验方案](../../../experiments/research/EXP-DAT-196-B1低频边界变换探索.md)
