---
title: EXP-INV-019 扩散生成与物理复核
summary: 三族晶胞训练和 MPB 复核完成，DDPM 与随机候选均未覆盖首个目标频率。
page_type: evidence
status: draft
audience: 逆向设计研究者、实验执行者与结果审阅者
owner: fangtoast
last_reviewed: 2026-11-17
reading_time: 5 minutes
primary_layer: L3
experiment_id: EXP-INV-019
evidence_level: solver_replay
evidence_date: 2026-11-17
evidence_scope: 单种子三族几何、DDPM与随机各20候选的有限BZ MPB评价
dataset_scope: 300基础结构及3000周期视图
validation_backend: wsl_mpb
evidence_status: pilot
source_artifacts:
  - runs/20261117/EXP-INV-019_summary_20261117
---

<!--
  Results of the generative inverse diffusion pilot.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-019 扩散生成与物理复核

**生成、筛选和真实 MPB 复核链条已完成。** 首个目标为 TE、B4–B5、频率 0.57。DDPM 与随机对照各 20 个锁定候选均完成 81 点 MPB 求解，两组均为 0/20 覆盖目标。每组预定的两个候选完成 9/17/25 网格、局部加密和分辨率检查，均未覆盖目标。证据为单种子 Pilot。

## 结果

| 项目 | 结果 |
|---|---|
| 几何数据 | 300 个基础结构、3000 个平移视图；2400/300/300 分组划分 |
| 真实标签 | 300/300 MPB 成功；圆孔、双孔、椭圆粗网格正间隙分别 0、0、1；0.57 覆盖均为 0 |
| DDPM 生成 | 128 个样本，128 个通过二值与填充率筛选，周期对称去重后 128 个；选 20 个 MPB 粗筛 |
| DDPM 物理结果 | 0/20 粗网格目标覆盖；两例加密均未命中，其中一例未通过采样数值门 |
| 随机对照 | 0/20 粗网格目标覆盖；两例加密均未命中，其中一例未通过采样数值门 |
| 旧数据参考 | 预定的 64×64 硬像素结构通过有限采样数值门，B4–B5 带边约 0.543258–0.615063，覆盖 0.57 |

三族物理标签中的唯一粗网格正间隙宽度约 0.000188，低于本轮 0.0005 的带边变化门；其状态仅作为数据分布诊断。目标带边与频率使用 (a/\lambda)。

## 生成质量与采样修正

圆孔和混合模型各训练 100 轮，验证最优噪声预测损失分别为 0.00574 和 0.00360。圆孔 64 样本同 checkpoint 对照中，原始反向采样的空隙连通分量数中位数为 145；同时启用 `x0` 截断与 posterior 方差后中位数为 1。两项调整的独立贡献需要消融。

混合模型 128 个输出的空隙连通分量数中位数为 1，按对齐栅格计算的训练集最近 Hamming 距离最小值为 0.00732。几何数据的验证圆孔到训练集最小 Hamming 距离为 0.000488，说明划分间仍有非常相近的结构。对齐距离不等同于周期对齐后的新颖性度量。

数据文件内早期 `base_fingerprint` 有偶数尺寸旋转索引偏差。对修正版本执行的 300 基础晶胞独立审计显示跨 split 的周期平移与 D4 等价碰撞为 0，审计结果以 `audit_v3` 为准。

全部 383 个 MPB shard 的单线程 worker 墙钟求和约 2.85 小时。两次训练与采样的 GPU 时间窗口按文件时间戳估计约 0.83 卡时；该口径不等于设备利用率或完整 CPU 账单。

## 决策与证据

当前三族参数范围在 81 点上未产生目标频率覆盖样本。下一轮应依据本批分布调整几何和目标采样，再验证新增数据的分辨率与全 BZ 带边。当前结果不支持目标逆向设计成功或跨种子性能结论。

- [综合统计与候选图集](../../../runs/20261117/EXP-INV-019_summary_20261117/summary.json)
- [三族标签统计](../../../runs/20261117/EXP-INV-019_label_report_20261117/summary.json)
- [DDPM 粗筛谱与失败记录](../../../runs/20261117/EXP-INV-019_mpb_ddpm_20261117/scores.json)
- [随机对照粗筛谱与失败记录](../../../runs/20261117/EXP-INV-019_mpb_random_20261117/scores.json)
- [旧参考结构复核](../../../runs/20261117/EXP-INV-019_reference_refine_20261117/refinement.json)
- [训练、数据和资源账本](../../../runs/20261117/EXP-INV-019_geometry_20261117/resource_ledger_v1.json)
