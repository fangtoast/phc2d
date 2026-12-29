---
title: EXP-INV-041 B8 引导强度对照
summary: 0.20 强度在同一开发噪声批仍为 0/64 确认覆盖，#23 的 WSL 与 M9 带边一致。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-09
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-041
evidence_level: solver_replay
evidence_date: 2026-12-09
evidence_scope: 20262381 单检查点、64 条开发噪声的三档同编号比较及一张 WSL 独立复核
dataset_scope: EXP-DAT-195/v51，B8–B9，目标频率 0.80
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261209/EXP-INV-041_202612090211
  - runs/20261209/EXP-INV-040_202612090133
  - runs/20261208/EXP-INV-037_202612081007
---

<!--
  Record the paired B8 guidance-strength pilot.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-041 B8 引导强度对照

**单步上限从 0.04 提至 0.20 后，M9 在该批 64 张原始输出中仍未确认覆盖 0.80。** 相同的续训前检查点、噪声和后验随机流下，强引导得到 0 张确认命中、59 张确认未中、5 张未判定；这与弱引导批次计数相同。该批已用于开发决策，不是独立成功率估计；#23 的 WSL 独立复核与 M9 两侧带边一致，仍确认未中。[实验规格](../../../experiments/research/EXP-INV-041-B8引导强度对照.md) · [逐编号三档对照](../../../runs/20261209/EXP-INV-041_202612090211/paired_strength.csv) · [独立复核](../../../runs/20261209/EXP-INV-041_202612090211/wsl_crosscheck.json)

| 条件 | 确认命中 | 确认未中 | 目标未判定 | 确认开隙 | 确认闭隙 | 开隙未判定 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 无引导 | 0 | 58 | 6 | 7 | 50 | 7 |
| 引导上限 0.04 | 0 | 59 | 5 | 7 | 51 | 6 |
| 引导上限 0.20 | 0 | 59 | 5 | 7 | 51 | 6 |

强引导的 49 张掩膜与无引导不同，每张改变 1–9 像素；与弱引导相同的有 19 张。#23 的 B9 下沿从无引导的 0.798292，经弱引导移至 0.798946、强引导移至 0.799290；最强这一档仍确认未中。无引导与强引导之间两侧带边变化均超过两次求解不确定度之和，弱、强两档的差异也刚超过各自合计不确定度。连续递增对该个例的效果不能推广到其他晶胞。[逐候选摘要](../../../runs/20261209/EXP-INV-041_202612090211/paired_strength_summary.json) · [采样重放](../../../runs/20261209/EXP-INV-041_202612090211/sampling_validation.json)

45 张新增掩膜经 M9 密集 MPB，预留 76、实际分配 33.98 CPU 小时；WSL 预留 4、实际分配 1.21 CPU 小时，合计 35.19。采样与代理回放约用 0.0484 GPU 卡时。[算力账目](../../../runs/20261209/EXP-INV-041_202612090211/costs.json) · [代理回放](../../../runs/20261209/EXP-INV-041_202612090211/surrogate_response.json)

**下一步：** 最后一档开发对照也未出现确认解，按预定条件停止强度递增，转向数据与生成机制诊断。任何方法进入三个训练种子独立新噪声和双向调频验证前，必须先通过物理确认。[最后一档阶段结果](EXP-INV-042-B8最终引导强度对照.md)
