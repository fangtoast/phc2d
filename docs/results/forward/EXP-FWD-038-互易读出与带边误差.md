---
title: EXP-FWD-038 互易读出与带边误差
summary: 在两个冻结全谱模型的最终线性层配对正负波矢后，数值满足互易性，两个开发域的目标裕量误差均未改善。
page_type: evidence
status: draft
audience: 正向建模与逆向优化研究者
owner: 正向模型负责人
last_reviewed: 2026-12-01
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-FWD-038
evidence_date: 2026-12-01
evidence_status: pilot
evidence_level: solver_replay
evidence_scope: 两个历史全谱模型、一个目标带对、两个有既有 MPB 全谱的开发域
dataset_scope: K5 原验证 1000 晶胞与 DAT-199 逆向候选 256 晶胞
validation_backend: mixed
source_artifacts:
  - runs/20261201/EXP-FWD-038_202612012351/metrics.json
  - runs/20261201/EXP-FWD-038_202612012351/edge_terms.npz
---

# EXP-FWD-038 互易读出与带边误差

**把 $k$ 与 $-k$ 的物理频率写成相同的输出行，无法解决这两套模型的 B4–B5 / 0.57 漏判。** 在固定强 Global–Local 和 ConvNeXt 权重上，只修改最后一层的权重与偏置。对 9×9 网格的 40 对反向波矢在物理量纲中取平均，自配对的原点原样输出。一次折算完成，前向算子数量不变。改后网络对任意隐特征都满足配对约束。两批 MPB 的 B4、B5 标签最大配对差分别为 0.0000321 和 0.0000203，低于预设 0.0005。[冻结假设与判据](../../../experiments/research/EXP-FWD-038-互易读出与带边误差.md) · [读出实现](../../../src/phc2d/models/band/reciprocal_readout.py)

| 骨干 / 开发集 | 裕量 MAE 原值 → 配对 | 前 64 粗命中 原值 → 配对 | 漏报 原值 → 配对 | 误报 原值 → 配对 |
|---|---:|---:|---:|---:|
| Global–Local / K5 | 0.004079 → 0.004092 | 6 → 6 | 3 → 3 | 4 → 5 |
| Global–Local / DAT-199 | 0.010872 → 0.010961 | 11 → 11 | 9 → 9 | 11 → 13 |
| ConvNeXt / K5 | 0.004728 → 0.004741 | 5 → 5 | 5 → 5 | 1 → 1 |
| ConvNeXt / DAT-199 | 0.009631 → 0.009677 | 12 → 12 | 8 → 8 | 6 → 6 |

以 $hat k$ 表示模型选出的极值波矢，$k^*$ 表示同一晶胞实际 MPB 极值位置。对每侧带边都有精确恒等式 $\hat\omega(\hat k)-\omega(k^*)=[\hat\omega(\hat k)-\omega(\hat k)]+[\omega(\hat k)-\omega(k^*)]$。第一项测选中位置的频率误差，第二项测选错位置对真实带边的影响。两项有符号，可以抵消。[逐晶胞分解及行定义](../../../runs/20261201/EXP-FWD-038_202612012351/run.meta.json)

| 原强 Global–Local | B4 / B5 选中位置频率残差的平均绝对值 | B4 / B5 位置项的平均绝对值 |
|---|---:|---:|
| K5 验证集 | 0.00304 / 0.00449 | 0.00096 / 0.00033 |
| DAT-199 候选池 | 0.01673 / 0.01592 | 0.01081 / 0.00515 |

在 K5 上，优先检验关键波矢的**频率值**是否学准。进入逆向像素域，B4 的位置项也明显增大，训练与评估应同时保留极值附近的一组波矢。数据支持继续比较带边邻域监督、稠密频谱头与波矢条件头；固定输出满足互易性在本任务的误差上没有显示优先级。形状导数及加密 MPB 判断需独立验证。[完整指标](../../../runs/20261201/EXP-FWD-038_202612012351/metrics.json) · [正向模型规划](../../forward/planning/面向逆向设计的正向代理.md)

复现入口为 `python -m phc2d.workflows.forward.band_diagnostics.reciprocal_readout --config configs/research/exp_fwd_038_reciprocal_readout.yaml --output <新目录> --device cuda:1`。本次在 WSL Ubuntu 的 `meep_env`、RTX 5090 上用 FP32 关闭 TF32 执行，与独立物理频率平均的最大输出差小于 $2\times10^{-6}$。原始 checkpoint、K5 文件及外池字节身份在[配置](../../../configs/research/exp_fwd_038_reciprocal_readout.yaml)中固定。
