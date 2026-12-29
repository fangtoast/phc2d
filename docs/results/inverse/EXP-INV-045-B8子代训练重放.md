---
title: EXP-INV-045 B8 子代训练重放
summary: 两组训练完成，历史控制检查点逐值重放未通过，转入同步控制物理对照。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-09
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-045
evidence_level: data_acceptance
evidence_date: 2026-12-09
evidence_scope: 训练种子 20262381 的配对训练及历史控制检查点逐值核验
dataset_scope: EXP-DAT-195/v51 开发集及八张认证子代，保留封存频率窗与母系划分
validation_backend: not_applicable
evidence_status: completed
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261209/EXP-INV-045_202612090812
---

<!--
  Record the B8 lineage training replay gate.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-045 B8 子代训练重放

**两组训练均完成 5000 步，但重新训练的控制组在第 4500 步未逐值复现历史检查点。** 因此历史频谱不能直接作为重新训练控制组的配对物理结果；本实验未执行原计划的采样验收。[结果与检查点哈希](../../../runs/20261209/EXP-INV-045_202612090812/results.json) · [逐参数核验](../../../runs/20261209/EXP-INV-045_202612090812/control_replay_tensor_check.json)

两组来自相同初始检查点和训练随机种子；子代组仅替换 320,000 个训练条件中预先指定的 1,024 个 B8 位置，四个开发母系各占 256 个位置。其余 318,976 个训练条件及 576 个验证条件保持逐值一致，并保留原封存窗和母系划分。[条件计划审计](../../../runs/20261209/EXP-INV-045_202612090812/condition_plan_audit.json) · [子代频谱](EXP-INV-044-B8子代窗口外频段.md)

控制组重训与历史检查点的 4,540,129 个参数中有 4,537,782 个不相等，最大绝对差为 0.00008278；差异原因尚未确定。控制组与子代组的最佳验证损失分别为 0.01183619 和 0.01183779，不能由损失判断 0.80 的物理交付能力。[训练结果](../../../runs/20261209/EXP-INV-045_202612090812/results.json)

训练共计约 0.367 GPU 卡时和 1.430 分配 CPU 小时；此处未新增 MPB 求解。[账目](../../../runs/20261209/EXP-INV-045_202612090812/costs.json)

后续采用同环境同步训练的控制组与子代组，在相同噪声及后验随机流下分别采样 64 张，再进行同协议物理对照；对照结果应单独判断。[EXP-INV-046 规格](../../../experiments/research/EXP-INV-046-B8同步控制配对验证.md)
