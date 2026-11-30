---
title: EXP-INV-024 训练、采样与 MPB 结果
summary: 三个弱条件模型的 72 个无引导候选和 72 个 PWE 引导候选，在 9×9 MPB 上均未覆盖指定频率。
page_type: evidence
status: draft
owner: fangxiao
audience: 逆向设计研究者
last_reviewed: 2026-11-20
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-024
planning_sync: completed
planning_ref: docs/inverse/planning/README.md
evidence_level: solver_replay
evidence_date: 2026-11-20
evidence_scope: N56 条件训练及 M9 对 72 个无引导和 72 个 PWE 引导候选的 9×9 采样复核，物理指标晋级门未通过
dataset_scope: 同一弱条件训练集，B2–B3、B3–B4、B4–B5 三个带对及匹配噪声的二值候选
validation_backend: mixed
evidence_status: blocked
source_artifacts:
  - docs/results/inverse/assets/exp_inv_024_visuals/training_convergence_and_speed.svg
  - docs/results/inverse/assets/exp_inv_024_visuals/mpb_signed_width_summary.svg
source_jobs:
  N56_training: [1839109, 1839110, 1839111]
  M9_MPB: [7525798, 7525799, 7525800, 7526147, 7526148, 7526149, 7530222, 7530223, 7530224]
---

# EXP-INV-024 训练、采样与 MPB 结果

已核对[逆向规划中的对应事项](../../inverse/planning/README.md)。

## 结论

带对条件已正确进入第二轮正式训练。U-Net、Fourier 和参数化 DiT 均完成 200 epoch 训练。相同初始噪声的 plain 采样和三个模型的 PWE 采样均完成，M9 对 72 个 plain 候选和 72 个 PWE 候选完成 MPB 计算。

当前批次没有候选在 9×9 全布里渊区采样下覆盖目标频率。PWE 的步长为 0.01，U-Net/Fourier 二值化后相对 plain 结果只改变 0–2 个像素，参数化 DiT 通过可微软渲染改变了约 176–316 个像素，但三种模型的 MPB 目标命中仍为 0。该结果不能支持“已完成目标带隙逆向设计”的结论，下一步应先调度目标可行域和引导强度实验。

## N56 条件训练

| 模型 | 作业 | train / val | wall time | 参数量 | peak GPU memory |
|---|---:|---:|---:|---:|---:|
| 周期 U-Net | 1839109 | 57,600 / 7,200 | 9,169.42 s | 4,538,977 | 2,570.62 MB |
| Fourier 分支 | 1839110 | 57,600 / 7,200 | 9,265.65 s | 4,604,770 | 2,618.69 MB |
| 参数化 DiT | 1839111 | 57,600 / 7,200 | 1,873.18 s | 717,985 | 56.08 MB |

三个 checkpoint 的 dataset SHA-256 均为 `7d0c24ace27225908f6fb8152c3439ee0ed9159ffca69a092ce0a72b8c22a2e0`，`condition_band_pairs` 均为 `[2, 3, 4]`。

## 采样

plain 使用 N56 作业 `1839560`、`1839562`、`1839564`。U-Net/Fourier PWE 按模型和带对拆分为 6 个 5090 作业 `1839653`–`1839658`。参数化 DiT PWE 使用 3 个 4090 作业 `1840103`–`1840105`。每个带对 8 个候选，固定 seed `20261120`。

## M9 MPB

| 采样组 | 候选数 | MPB 完成 | 目标命中 | M9 作业 |
|---|---:|---:|---:|---|
| plain | 72 | 72 | 0 | 7525798–7525800 |
| U-Net/Fourier PWE | 48 | 48 | 0 | 7526147–7526149 |
| DiT PWE | 24 | 24 | 0 | 7530222–7530224 |

plain 候选的平均 signed width 分别为 B2–B3 `-0.0695`、B3–B4 `-0.0898`、B4–B5 `-0.0258`。PWE 候选对应为 `-0.0647`、`-0.0878`、`-0.0226`。所有候选的 `sampled_target_hit` 均为 false。

DiT-PWE 的平均 signed width 为 B2–B3 `-0.0777`、B3–B4 `-0.0927`、B4–B5 `-0.0314`，同样没有目标命中。

M9 每个分片使用 4 个 worker 和 16 GB 节点内存，单个 8–24 候选分片约 0.9–1.7 分钟，MaxRSS 约 8.4 GB。

## 可视化

- [训练收敛与训练速度](assets/exp_inv_024_visuals/training_convergence_and_speed.png)
- [B4–B5 结构、全布里渊区和 Γ–X–M–Γ 能带](assets/exp_inv_024_visuals/b4_b5_structure_fullbz_path_comparison.png)
- [U-Net plain 扩散轨迹](assets/exp_inv_024_visuals/b4_b5_unet_diffusion_trajectory.png)
- [各带对 MPB signed width 汇总](assets/exp_inv_024_visuals/mpb_signed_width_summary.png)

扩散轨迹使用条件正确的 U-Net checkpoint、B4–B5、目标频率 0.570 和 seed `20261120` 在本地 CPU 重建。最终结构和 MPB 频谱来自 N56/M9 正式产物。N56 调度器短暂不可用，因此本轮没有额外提交远端轨迹作业。

## 证据边界

早先作业 `1838533`–`1838535` 使用了未包含带对条件的旧远端配置，训练成功但不计入条件控制结果。本页只纳入第二轮条件正确的 checkpoint、匹配噪声采样和 M9 MPB 结果。
