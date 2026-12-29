---
title: EXP-INV-064 B8 近闭隙多步开隙诊断
summary: 八张近闭隙晶胞均可分辨增宽，七张确认开隙但无目标覆盖。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-10
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-064
evidence_level: solver_replay
evidence_date: 2026-12-10
evidence_scope: 单种子八个近闭隙母本及一次 WSL 独立复核
dataset_scope: EXP-INV-063 的 B8 / 0.80 确认闭隙输出
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261210/EXP-INV-064_202612100804
---

<!--
  Record the repeated boundary-width diagnostic.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-064 B8 近闭隙多步开隙诊断

**八张扰动相对确认闭隙母本均实现可分辨的真实带宽增加，其中七张确认开隙；没有晶胞确认覆盖 0.80。** 结果通过预设局部开隙门，支持继续检验多步开隙与中心引导的纯噪声配对。此处从已有晶胞出发，不计生成交付。[冻结规格](../../../experiments/research/EXP-INV-064-B8近闭隙多步开隙诊断.md) · [逐候选带边](../../../runs/20261210/EXP-INV-064_202612100804/candidate_results.csv)

八个母本从 [EXP-INV-063](EXP-INV-063-B8中心引导纯噪声配对试点.md) 的 0.80 确认闭隙输出中按真实带宽由大到小冻结；每张扰动连续执行三次代理宽度引导，每次最多更改八个周期边界像素。八张带宽增量约为 0.00424–0.01120，均超过两次总不确定度之和的两倍。七个新开隙均未覆盖目标，剩余一张仍确认闭隙。

编号 37 的扰动经 WSL Ubuntu `meep_env` 独立复核，带边与远端逐值一致，确认开隙但未覆盖。远端预留 12.67 分配 CPU 小时，计入独立复核实际约 5.70 分配 CPU 小时及 0.0341 GPU 卡时。[独立复核](../../../runs/20261210/EXP-INV-064_202612100804/wsl_crosscheck.json) · [成本](../../../runs/20261210/EXP-INV-064_202612100804/costs.json)

下一步将多步增宽与受限中心引导组合，固定同噪声双频控制组验证纯噪声输出，不把局部开隙直接视作目标交付。[配对试点](../../../experiments/research/EXP-INV-065-B8多步开隙与中心引导试点.md)
