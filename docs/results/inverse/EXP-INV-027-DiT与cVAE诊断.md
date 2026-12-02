---
title: EXP-INV-027 DiT 与 cVAE 诊断
summary: 三种子物理复核显示两种基线的匹配命中很少；图块边界与阈值连接现象值得单独检验。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangxiao
last_reviewed: 2026-12-02
reading_time: 5 minutes
primary_layer: L3
experiment_id: EXP-INV-027
planning_sync: completed
planning_ref: docs/inverse/planning/README.md
evidence_level: solver_replay
evidence_date: 2026-12-02
evidence_scope: 三带对六请求三种子 DiT 与 cVAE 基线及补充 MPB 回放
dataset_scope: v51 九千晶胞及母系划分
validation_backend: mixed
evidence_status: completed
source_artifacts:
  - runs/20261201/EXP-INV-027_202612011735
---

<!--
  Paired DiT and cVAE physical and geometry diagnostics.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-027 DiT 与 cVAE 诊断

**两种模型的匹配目标确认命中均较少；像素 DiT 存在可复现的图块边界异常。** 在 18 个「种子、请求」组的 1,152 个匹配输入中，DiT 确认命中 6 个、未判定 14 个，cVAE 确认命中 6 个、未判定 20 个。各组仍以 64 个原始候选为分母。U-Net 的 B3 频率响应强于这两种基线，见 [U-Net 配对复核](EXP-INV-027-U-Net首轮诊断.md)。

| 带对 | 训练种子 | DiT 低频、高频 | cVAE 低频、高频 |
|---|---:|---|---|
| B3–B4 | 20262381 | 0/0、0/1 | 0/4、0/2 |
| B3–B4 | 20262382 | 0/0、0/0 | 0/0、0/0 |
| B3–B4 | 20262383 | 0/0、0/0 | 0/3、0/2 |
| B4–B5 | 20262381 | 0/1、2/1 | 0/2、0/2 |
| B4–B5 | 20262382 | 0/1、2/2 | 3/2、0/0 |
| B4–B5 | 20262383 | 1/0、1/1 | 2/0、1/1 |
| B7–B8 | 20262381 | 0/0、0/0 | 0/1、0/1 |
| B7–B8 | 20262382 | 0/2、0/3 | 0/0、0/0 |
| B7–B8 | 20262383 | 0/0、0/2 | 0/0、0/0 |

每格为两个目标各自的「确认命中／未判定」；低／高频依次为 B3 的 0.44／0.49、B4 的 0.54／0.59、B7 的 0.56／0.59。在每个模型、种子和目标组内，经过周期平移与 D4 去重及与开发库 1% 像素近重复检查后的合格数，均等于表中的确认命中数；不同组之间不可直接相加。交叉评分四格、双命中、逐种子收益和保守区间见 [DiT](../../../runs/20261201/EXP-INV-027_202612011735/dit_paired_completed/) 与 [cVAE](../../../runs/20261201/EXP-INV-027_202612011735/cvae_paired_completed/)。即使全为确认阴性的种子，单比较的保守 95% 区间仍约为 ±6.6 个百分点；因此不能认定频率收益小于 5 个百分点。

DiT 按周期等价形状计权后，8 像素图块边界的材料跳变率平均约 7.87%，图块内部约 4.60%；同网格 v51 开发集分别为 4.35%／4.35%，U-Net 为 4.20%／4.24%。统计保留原始图块位置。[候选诊断](../../../runs/20261201/EXP-INV-027_202612011735/dit_geometry_diagnostics.json) · [v51 参照](../../../runs/20261201/EXP-INV-027_202612011735/patch_reference_v51_development.json) · [U-Net 参照](../../../runs/20261201/EXP-INV-027_202612011735/patch_reference_unet.json)

cVAE 解码概率落在 `[0.45, 0.55]` 的像素平均约占 3.02%；阈值从 0.45 到 0.55 时约 10.76% 的样本出现材料周期连通分量拆分，约 26.82% 出现互补空隙方向的拆分。[阈值诊断](../../../runs/20261201/EXP-INV-027_202612011735/cvae_geometry_diagnostics.json)

将几何指标与匹配目标带边裕量在每个目标和种子内中心化后，DiT 边界跳变差与裕量的描述性相关系数约为 -0.062，cVAE 材料连接拆分指示与裕量约为 -0.088；未判定候选未进入该关联。它们是观察性统计，不能证明几何现象造成物理结果变差。[逐候选配对与摘要](../../../runs/20261201/EXP-INV-027_202612011735/dit_diagnosis_summary.json) · [cVAE 摘要](../../../runs/20261201/EXP-INV-027_202612011735/cvae_diagnosis_summary.json) 另一个解释是训练尚未稳定：DiT 三种子的验证损失从 25k 到 50k 下降约 40–45%，应在对比中保留同一步数的训练轨迹。

各模型从随机初始化训练 50k 步、batch 64，同用冻结条件计划；首轮各 1,152 个生成实例。 三个种子的纯训练墙钟时间之和：DiT 约 1,900.37 秒（0.528 单卡小时），cVAE 约 886.67 秒（0.246 单卡小时）；首轮六请求两批采样的计时分别合计 102.85 秒和 29.28 秒。[训练与采样记录](../../../runs/20261201/EXP-INV-027_202612011735/comparison_training_records.tar)DiT 和 cVAE 的补充密集复核分别分配约 885.39、981.08 CPU 小时，实际 CPU 时间约 646.53、730.02 小时，分别另有汇总作业。[DiT 账目](../../../runs/20261201/EXP-INV-027_202612011735/dit_paired_completed/accounting.txt) · [cVAE 账目](../../../runs/20261201/EXP-INV-027_202612011735/cvae_paired_completed/accounting.txt) 所有结果使用 M9 MPB 协议；已有 WSL 对照是 U-Net 首轮的评分复算与四张掩膜粗频谱抽查，不代表这些补充分片已全部独立在 WSL 重新求解。

**后续结果：** [周期接缝读出消融](EXP-INV-027-周期接缝消融.md)已完成，未显示可重复的边界或物理收益。U-Net 继续进行主请求扩域评价，预留物理结果在模型选型前封存。
