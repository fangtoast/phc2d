---
title: EXP-INV-027 U-Net 首轮诊断
summary: 三种子 U-Net 的配对补充复核显示 B3 频率条件收益可重复，其他带对仍有不确定性。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangxiao
last_reviewed: 2026-12-02
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-027
planning_sync: completed
planning_ref: docs/inverse/planning/README.md
evidence_level: solver_replay
evidence_date: 2026-12-02
evidence_scope: 三带对六请求的三种子U-Net配对生成、补充MPB复核与检索对照
dataset_scope: v51九千晶胞及母系划分
validation_backend: mixed
evidence_status: completed
source_artifacts:
  - runs/20261201/EXP-INV-027_202612011735
---

<!--
  First-stage paired U-Net physical replay.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-027 U-Net 首轮诊断

**B3–B4 的频率条件产生可重复收益，B4–B5 和 B7–B8 的收益仍有不确定性。** 三个种子在 B3 的两个目标上，匹配频率输入均优于另一频率输入，逐种子的保守 95% 区间下界均为正；相对仅带对组的点估计也为正，但一个单种子方向的区间跨零。B4 和 B7 的逐种子区间仍允许超过 5 个百分点的收益，不能判为收益很小。继续完成 cVAE 和像素 DiT 对照，再决定创新模块。这里是 M9 求解器回放，整个实验和项目正式验收仍在进行。[实验方案](../../../experiments/research/EXP-INV-027-v51基线诊断.md) · [逆向规划](../../inverse/planning/README.md)

| 带对 | 种子 | 低频输入→低频目标 | 低频输入→高频目标 | 高频输入→低频目标 | 高频输入→高频目标 |
|---|---:|---:|---:|---:|---:|
| B3–B4 | 20262381 | 31/0 | 0/0 | 2/0 | 21/0 |
| B3–B4 | 20262382 | 32/0 | 1/0 | 2/0 | 23/1 |
| B3–B4 | 20262383 | 27/1 | 0/1 | 2/1 | 26/1 |
| B4–B5 | 20262381 | 6/2 | 0/1 | 0/1 | 5/1 |
| B4–B5 | 20262382 | 3/2 | 0/1 | 0/1 | 6/2 |
| B4–B5 | 20262383 | 4/1 | 0/1 | 0/1 | 2/1 |
| B7–B8 | 20262381 | 5/4 | 2/1 | 0/2 | 15/3 |
| B7–B8 | 20262382 | 13/3 | 0/1 | 3/0 | 10/1 |
| B7–B8 | 20262383 | 16/2 | 0/0 | 2/1 | 15/1 |

每格为「确认命中数／未判定数」，分母均为 64；其余为确认不命中。各带对低／高频分别为 0.44／0.49、0.54／0.59、0.56／0.59。完整的四格矩阵、双命中、两方向命中与裕量差、相对仅带对组的比较和保守区间见 [B3](../../../runs/20261201/EXP-INV-027_202612011735/unet_paired_completed/paired_b3.json)、[B4](../../../runs/20261201/EXP-INV-027_202612011735/unet_paired_completed/paired_b4.json)、[B7](../../../runs/20261201/EXP-INV-027_202612011735/unet_paired_completed/paired_b7.json)。

带对仅条件组和频率条件组分别训练三个种子，均从随机初始化训练 50,000 步，batch 64，使用同一数据、增强、条件计划与验证目标。六个作业的 50k 验证损失均低于各自 25k 值；从 7k 到 50k 的轨迹和 checkpoint 身份见[训练记录](../../../runs/20261201/EXP-INV-027_202612011735/unet_training_records.tar)。固定噪声切换频率的平均原始像素差在 B3、B4、B7 分别约为 12.5%、9.3%、4.5%；周期平移对齐后约为 11.7%、9.3%、4.5%。像素变化只说明几何响应。[逐候选像素差](../../../runs/20261201/EXP-INV-027_202612011735/unet_pixel_diagnostics.json)

1,728 个原始生成实例均完成 81 点十带粗筛，恰有 1,728 张不同原始掩膜。首轮按冻结规则复核 680 个掩膜与带对组合，其中 673 个通过数值稳定门，7 个未通过。补充复核 1,055 个与同带对配对比较有关的掩膜与带对，合并后共 1,735 项；其中 39 项至少有一个频率评分未判定，可能涉及数值门或带边余量。对确认命中形状按周期平移与 D4 对称去重，再与开发集比较，允许的近重复阈值为总像素的 1%；[补充后的逐组统计](../../../runs/20261201/EXP-INV-027_202612011735/unet_paired_completed/novelty.json)将两种条件组分开。原始合并版本不用于结论。

M9 与 WSL 对首轮密集结果生成的汇总及评分文件哈希一致；另用 WSL `meep_env` 对四张掩膜独立计算 81 点十带频谱，逐点与 M9 的最大差为约 `6e-8`。[WSL 对照](../../../runs/20261201/EXP-INV-027_202612011735/wsl_physics_crosscheck/spectrum_comparison.json) · [原始首轮物理汇总](../../../runs/20261201/EXP-INV-027_202612011735/unet_analysis/physical_summary.json)

检索对照按开发库已有认证带边裕量排序，每目标直接取 64 个晶胞，六个目标均为 64/64 确认命中。同一批母体各做一次周期局部变形后，六个目标依次确认 64、63、60、63、60、63 个；另有 0、1、2、0、2、0 个未判定。检索利用已有物理标签，变形候选由已知母体产生，应与随机噪声生成的独立结构数分开解释。[逐候选物理结果](../../../runs/20261201/EXP-INV-027_202612011735/retrieval_summary/physical_summary.json) · [近重复统计](../../../runs/20261201/EXP-INV-027_202612011735/retrieval_summary/novelty.json)

六个训练作业纯训练共约 4.66 GPU 卡时，两组采样分别约 138 秒和 246 秒；U-Net 首轮 M9 粗筛分配约 8.21 CPU 小时，密集复核分配约 513.61 CPU 小时，实际 CPU 时间分别为 5.46 和 368.40 小时。[作业账目](../../../runs/20261201/EXP-INV-027_202612011735/unet_accounting_m9.txt)。补充密集复核另分配约 915.53 CPU 小时、实际消耗 666.54 CPU 小时，汇总分配约 0.56 CPU 小时。[补充作业账目](../../../runs/20261201/EXP-INV-027_202612011735/unet_paired_completed/accounting.txt)。原先的 680 项、数值门、候选分母和不利结果均保留。[cVAE、DiT 诊断](EXP-INV-027-DiT与cVAE诊断.md)与[周期接缝消融](EXP-INV-027-周期接缝消融.md)已完成；[主请求扩域](EXP-INV-027-U-Net主请求扩域.md)的检索和变形对照已完成。
