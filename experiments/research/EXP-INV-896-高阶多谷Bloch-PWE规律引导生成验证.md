---
title: EXP-INV-896 高阶多谷可微 Bloch-PWE 规律引导扩散与流匹配生成验证
summary: 将 EXP-PHY-010 冻结的零神经代理多谷各向异性张量 Bloch-PWE 混合规律（MV-Hybrid-TPWE）结合周期 TV 接入 3 种子冻结 U-Net DDPM 与 50 步 Flow Matching 先验，在 B4–B5、B7–B8、B8–B9 主任务与封存未见频率上验证高阶带隙合法命中率突破。
page_type: experiment
status: draft
audience: 光子晶体与生成式逆向设计研究者
owner: fangtoast
last_reviewed: 2026-12-25
primary_layer: L3
experiment_id: EXP-INV-896
---

<!--
  Formal experiment specification for EXP-INV-896.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-896 高阶多谷可微 Bloch-PWE 规律引导扩散与流匹配生成验证

## 研究问题

在零生成骨干重训、零神经网络代理训练、零在线 MPB 调用与统一 3 种子（`20262381, 20262382, 20262383`）配对纯噪声条件下：
1. **高阶多谷带对（`B4–B5`、`B7–B8`、`B8–B9`）在线引导突破**：将 `EXP-PHY-010` 冻结的 `MV_HYBRID_TPWE`（各向异性子像素张量 Bloch-PWE 多谷光滑包络 + 四波三谱截断残差）结合周期 TV（`G6`）注入冻结的 `Gap-Only DDPM`、`Freq-Cond DDPM` 与 **50 步 ODE `U-Net Flow Matching`**，能否在单公式 `M2 + TV` / `M2_HO_TRI + TV` 低效或失效的高阶任务——`B4–B5`（`0.54, 0.59`）、`B7–B8`（`0.56, 0.59`）与 `B8–B9`（`0.76, 0.80`）——上显著提升真实 MPB **无孤立像素合法命中率（Screened Hit）** 与单连通命中率？
2. **高阶封存未见频率零样本泛化**：在训练期严格排除的高阶封存频率——`B4–B5 / 0.62`、`B7–B8 / 0.58`、`B8–B9 / 0.78`——上，零重训 `MV_HYBRID_TPWE + TV` 能否显著超越无引导条件模型与单公式傅里叶相位引导？
3. **高阶零在线 MPB `Best-of-64` 重排与加密/跨环境物理验收**：使用 `MV_HYBRID_TPWE` 对每批 64 个候选做零 MPB 离线合法重排（与单次采样严格分列），并对核心命中样本与贴边样本执行 `r=128` 加密求解及本地 WSL `Ubuntu` (`meep_env`) 独立复核（强制 `num_bands = max(11, lb + 2)`），验证高阶带隙命中的数值收敛性与跨平台零偏差。

## 受控变量、门控与预算

- **Step 1（单种子门控，`20262381`）**：仅在主频点开发批校准步长 $\eta$ 与引导间隔，严禁使用封存频率（`0.62, 0.58, 0.78`）调参；只有合法命中率高于无引导与线性 `M2_HO_TRI + TV` 且无孤立像素合法率保持稳健时，冻结超参进入 3 种子。
- **Step 2（3 种子正式验收，`20262381..20262383`）**：每个（先验、引导器、目标频率、种子）固定生成 64 个不筛选候选（高阶双频带对每行 `384` 次 MPB 求解，3 个封存高阶频率每行 `576` 次 MPB 求解），保留全部闭隙与未中分母。
- 预算上限：N56 $\le 1.5$ GPU 卡时，M9 1,024 核 $\le 250$ CPU 核时，本地 WSL `meep_env` $\le 25$ 分钟。
