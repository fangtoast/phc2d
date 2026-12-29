---
title: EXP-INV-046 B8 子代配对物理对照
summary: 同环境两组各 64 张纯噪声输出均未确认覆盖 0.80，代表晶胞经 WSL 独立复核。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-09
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-046
evidence_level: solver_replay
evidence_date: 2026-12-09
evidence_scope: 单训练种子同步控制与子代组在同一冻结噪声批的 B8–B9 / 0.80 物理对照
dataset_scope: EXP-DAT-195/v51 和八张开发母系子代，保留封存窗与原母系划分
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261209/EXP-INV-046_202612090841
---

<!--
  Record the matched B8 physical pilot.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-046 B8 子代配对物理对照

**单训练种子 20262381 的两组各 64 张原始输出均未确认覆盖 0.80。** M9 密集频谱及归档复用完成，每组一例经 WSL 独立复核，与 M9 的上下带边逐值一致。子代组未达到进入三种子复验的单种子门槛。[实验规格](../../../experiments/research/EXP-INV-046-B8同步控制配对验证.md) · [逐候选带边](../../../runs/20261209/EXP-INV-046_202612090841/dense_candidates.csv) · [独立复核](../../../runs/20261209/EXP-INV-046_202612090841/wsl_crosscheck.json)

| 组别 | 确认覆盖 | 确认未中 | 未判定 | 确认开隙 | 确认闭隙 | 开闭隙未判定 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 同步控制 | 0 | 60 | 4 | 10 | 48 | 6 |
| 子代训练 | 0 | 59 | 5 | 8 | 50 | 6 |

确认开隙中，控制组 6 张目标低于带隙、4 张目标高于带隙；子代组分别为 6 张和 2 张。两组没有确认解，去重解数均为零。每个编号使用相同初始噪声与后验随机流；归档原始噪声批用于开发判断，不是独立新噪声复验。[逐组统计](../../../runs/20261209/EXP-INV-046_202612090841/m9_summary.json) · [随机流核验](../../../runs/20261209/EXP-INV-046_202612090841/sampling_validation.json)

64 对中 57 对在两端都通过数值门。子代组相对控制组的 B8 上沿变化中位数为 +0.000225，B9 下沿为 -0.000023；变化方向不一致，不能由此声称带隙整体朝目标移动。两组的同编号掩膜差异中位数为 0.43% 像素，2 对完全一致。[逐编号配对](../../../runs/20261209/EXP-INV-046_202612090841/paired_by_noise.csv) · [代表晶胞](../../../runs/20261209/EXP-INV-046_202612090841/representative_cells.png)

两组均从同一初始检查点训练 5000 步，固定使用 4500 步检查点；仅预定的 1,024 个训练抽样位置不同。历史控制重训未逐值重放，因此这里重新评估同步控制组，而非把历史结果作为完整控制批。[训练重放结果](EXP-INV-045-B8子代训练重放.md)

75 张不同掩膜新增 M9 密集频谱，其余复用已验证掩膜与求解协议的归档；M9 实际分配 47.29 CPU 小时。采样含一次中断共计 0.0695 GPU 卡时；已发生的训练资源单列。两例 WSL 复核曾因实例中断而停止，保守计入不超过 2 CPU 小时，并复用身份一致的已完成网格续算；本轮分配 CPU 总用量上界为 50.50 小时，低于 211 小时预留。[归档核验](../../../runs/20261209/EXP-INV-046_202612090841/cache_index_audit.json) · [账目](../../../runs/20261209/EXP-INV-046_202612090841/costs.json) · [WSL 中断记录](../../../runs/20261209/EXP-INV-046_202612090841/wsl_interruption.json)

本试点结束，不能据此判断更高曝光量或其他训练方法的效果；继续研究前保留原三种子纯噪声稳定交付及双向调频门。
