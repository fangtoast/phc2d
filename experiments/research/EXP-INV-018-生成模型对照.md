---
title: EXP-INV-018 生成模型对照
summary: C05 网格生成与低维概率生成模型的统一接口和公平比较协议。
page_type: experiment
status: draft
audience: 逆向设计研究者、模型实现者与证据审阅者
owner: fangtoast
last_reviewed: 2026-11-16
primary_layer: L4
experiment_id: EXP-INV-018
work_package: INV-GEN-001
---

# EXP-INV-018 生成模型对照

## 研究问题

在同一条件字段、结构表示、候选预算和 replay 协议下，比较标准条件 DDPM、周期条件 DDPM、cVAE、cGAN、MDN 与 cINN 的候选健康度、目标一致性、多样性和计算成本。

## 模型分组

网格赛道使用 standard_conditional_ddpm_grid、periodic_conditional_ddpm_grid、conditional_vae_grid 和 conditional_gan_grid。低维参数赛道使用 mdn_parametric 和 cinn_parametric。现有 mixture_conditional_generator 作为项目 incumbent 单独记录。

## 固定合同

- 条件字段为 target_frequency、target_gap、lower_band_index、polarization 和 objective_type。
- 结构输入由 representation metadata 决定，首轮 smoke 使用 binary_mask。
- 网格模型共享输入 shape、训练划分、候选数、top-M 规则和 replay 选择规则。
- 低维模型使用参数向量或 Fourier 系数，不与网格模型合并为一个排行榜。
- 模型代码不调用 MPB 或 Meep。

## 预注册指标

validity_rate、unique_rate、diversity_hamming、morphology_score、best_of_k_surrogate_mre、best_of_k_replay_mre、surrogate_replay_gap、candidate_sampling_time_s、surrogate_ranking_time_s 和 parameter_count。

## 证据边界

随机张量和合成几何 smoke 只证明接口、shape、采样和候选协议。正式训练和 real-MPB replay 需要在数据表示、split、forward surrogate 和 replay 合同冻结后单独执行。

## DiT 与设计变量探索

在二维 TE B4–B5 上，从头训练周期 U-Net、图块 DiT 和晶格相对注意力 DiT，以同一预算生成结构并逐个提交 MPB。另一组在 Q01 孔布局族中比较参数 DiT、均匀提议和基于带边插值的候选筛选。两组分别回答骨干选择和设计变量选择的问题。见[探索配置](../../configs/research/exp_inv_018_dit_layout_pilot.yaml)与[物理回放结果](../../docs/results/inverse/EXP-INV-018-DiT与孔布局.md)。

投影试验固定周期 U-Net 检查连续 Bloch 引导能否传到二值晶胞，并把二值界面翻转和 Q01 物理残差排序作为补充路线。见[投影配置](../../configs/research/exp_inv_018_bloch_projection_pilot.yaml)与[投影结果](../../docs/results/inverse/EXP-INV-018-Bloch投影与残差排序.md)。
