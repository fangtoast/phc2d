---
title: EXP-DAT-197 B1物理引导配对粗筛
summary: 178对独立母体与引导后代均无0.23粗覆盖，16个最近候选密集复核也无可靠覆盖。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-197
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 独立母体及PWE引导后代的81点MPB配对粗筛和16个粗阴性密集复核
dataset_scope: 256个独立母体中通过几何筛查的178对
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-197_202611232300
---

<!--
  Paired low-frequency PWE proposal and parent coarse screening.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-197 B1物理引导配对粗筛

256个独立随机母体中，178对母体与 PWE 引导后代通过预设几何筛查。81点 MPB 粗筛中，**母体与后代均没有 B1–B2 带隙覆盖0.23**；最接近目标的16个不同结构密集复核后也没有可靠覆盖0.23，其中1个保留稳定带隙。[配对结果](../../../runs/20261123/EXP-DAT-197_202611232300/paired_coarse_summary.json) · [密集复核](../../../runs/20261123/EXP-DAT-197_202611232300/dense_comparison.json)

| 结果 | 原母体 | PWE引导后代 |
|---|---:|---:|
| 有效配对 | 178 | 178 |
| 81点 B1–B2 粗开隙 | 28 | 24 |
| 粗覆盖0.23 | 0 | 0 |

178个后代中142个与自身母体完全相同，复用其 MPB 结果；另外36个单独求解。其余78对因后代近重复而隔离，其中包含退化结构。以上筛查后的配对不是无条件随机母体的总体统计，也不证明目标不可实现。[选样与复用](../../../runs/20261123/EXP-DAT-197_202611232300/paired_selection.json) · [近重复筛查](../../../runs/20261123/EXP-DAT-197_202611232300/child_near_summary.json)

保留稳定带隙的结构，其密集采样带边约为0.25358–0.27871，带边误差合计约0.0000223，未覆盖0.23。[逐候选记录](../../../data/generated/exp_dat_197_b1_0_230_closest_negative_verified_v1/manifest.json)

PWE 是提案阶段的有限阶物理近似，并不是已训练的主动学习模型。其余粗阴性未密集复核，不能将粗筛零命中解释为全体候选的最终物理结论。[实验方案](../../../experiments/research/EXP-DAT-197-B1低频物理引导配对探索.md)
