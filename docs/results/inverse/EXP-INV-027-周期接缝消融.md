---
title: EXP-INV-027 周期接缝读出消融
summary: 周期卷积读出未改善 DiT 图块边界统计，六请求物理比较尚不支持其收益。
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
evidence_scope: 三带对六请求三种子周期接缝读出与像素 DiT 的同噪声消融
dataset_scope: v51 九千晶胞及母系划分
validation_backend: mixed
evidence_status: completed
source_artifacts:
  - runs/20261201/EXP-INV-027_202612011735
---

<!--
  Periodic seam readout ablation for the v51 inverse baseline.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-027 周期接缝读出消融

**本次周期接缝读出没有表现出可重复的几何或物理收益，不作为已验证的创新机制。** 在三个带对的六个请求上，接缝 DiT 与原像素 DiT 各有 1,152 个匹配目标实例，各确认命中 6 个，分别有 15 和 14 个未判定。逐目标、种子的同噪声配对区间均包含零，且上限均超过预先登记的 5 个百分点；因此结果也不能排除较小样本下的实际收益。[逐组配对结果](../../../runs/20261201/EXP-INV-027_202612011735/seam_vs_dit_paired.json)

| 带对和目标 | 接缝 DiT 三种子 | 原 DiT 三种子 |
|---|---|---|
| B3–B4，0.44 | 0/0、0/1、0/0 | 0/0、0/0、0/0 |
| B3–B4，0.49 | 0/0、0/0、0/0 | 0/1、0/0、0/0 |
| B4–B5，0.54 | 1/0、1/2、0/3 | 0/1、0/1、1/0 |
| B4–B5，0.59 | 3/4、0/2、1/0 | 2/1、2/2、1/1 |
| B7–B8，0.56 | 0/0、0/1、0/1 | 0/0、0/2、0/0 |
| B7–B8，0.59 | 0/0、0/0、0/1 | 0/0、0/3、0/2 |

每格为「确认命中／未判定」，每种子每请求 64 个原始候选，种子顺序为 20262381、20262382、20262383。 接缝 DiT 各组确认命中经过周期等价去重和与开发库 1% 像素近重复检查后的合格数均与命中数相同；不同组的合格数不能直接相加。[合格晶胞统计](../../../runs/20261201/EXP-INV-027_202612011735/seam_paired_completed/novelty.json)对所有确认阴性的配对，单组保守 95% 区间仍约为 ±6.62 个百分点。频率条件、采样种子和噪声编号配对；这些区间为各组分别计算，不表示跨组多重比较后的联合置信度。[接缝物理结果](../../../runs/20261201/EXP-INV-027_202612011735/seam_paired_completed/physical_summary.json) · [原 DiT 结果](../../../runs/20261201/EXP-INV-027_202612011735/dit_paired_completed/physical_summary.json)

周期等价形状计权后，接缝 DiT 图块边界与内部材料跳变率分别约 8.07% 和 4.65%，原 DiT 分别约 7.87% 和 4.60%；每个目标和种子的边界率平均差约 +0.20 个百分点。新增卷积学习到的中心权重大于邻域权重，呈现主要的逐像素缩放，不能据此推断训练中跨块连接得到修复。[几何对照](../../../runs/20261201/EXP-INV-027_202612011735/seam_vs_dit_geometry.json) · [权重](../../../runs/20261201/EXP-INV-027_202612011735/seam_weights_summary.json) 原 DiT 验证损失在 25k 至 50k 仍明显下降，固定 50k 的比较不能排除更长训练改变结果。

模型在原有 8×8 图块 DiT 输出后增加零初始化的残差 3×3 周期卷积，保留频率编码与训练预算；它独立于已有倒格矢相对注意力模型。三个新模型均从随机初始化训练 50k 更新，纯训练合计约 0.554 GPU 小时，首轮六请求两批采样合计 108.04 秒；25 个冻结频率的三种子重采样作业墙钟之和为 342 秒，包含启动和写出。[训练与采样记录](../../../runs/20261201/EXP-INV-027_202612011735/seam_training_records_v2.tar.gz)新增 1,089 个掩膜和带对的补充密集复核分配约 833.67 CPU 小时，实际约 621.34 CPU 小时；初始密集复核另分配约 65.90 CPU 小时。[账目](../../../runs/20261201/EXP-INV-027_202612011735/seam_paired_completed/accounting.txt)

物理结果来自 M9 MPB 回放；四张新模型掩膜的 WSL 独立 81 点频谱与远端最大差约 1.2×10⁻⁷。该抽查不是对全部密集结果的 WSL 独立正式验收。[抽查](../../../runs/20261201/EXP-INV-027_202612011735/seam_wsl_crosscheck/spectrum_comparison.json)

**下一步：** 选择已有周期 U-Net 继续 17 个主请求的扩域评价，并保留检索对照及未判定范围。接缝模型不进入声称成功的新模型全量比较；八个预留频率的物理结果仍封存。若后续开展新的创新实验，应先针对当前未解决的频率控制或几何问题建立独立假设与预算，而非将本消融视为有效。
