---
title: EXP-INV-895 PhysLaw-Diff 全域 TV 扩展、跨骨干通用引导与交付验证
summary: 冻结 U-Net/DiT × DDPM/Flow Matching 四类生成基座，系统验证 PhysLaw + Periodic TV 的全任务扩展、CNN+TV 公平对照、高阶/软拓扑公式升级与应用端双档清理复算。
page_type: experiment
status: draft
audience: 光子晶体与生成式 AI 研究者
owner: fangtoast
last_reviewed: 2026-12-26
primary_layer: L3
experiment_id: EXP-INV-895
---

# EXP-INV-895 PhysLaw-Diff 全域 TV 扩展、跨骨干通用引导与交付验证

## 研究问题

在零模型重训、零在线 Maxwell 求解与统一 3 种子配对噪声（`20262381, 20262382, 20262383`）条件下：
1. **全域 `Spectral + TV (G6)` 与 `CNN + TV` 公平帕累托对照**：将 `G6 (λ_V = 0.05)` 扩展至全部 8 个主任务（B1–B5）与 4 个预留未见频率（`.27, .47, .46, .62`），并为像素空间 `CNN` 引导加上完全相同的周期 TV 算子（在 B3–B4 单种子扫最优 $\lambda_V^{\text{CNN}}$ 后冻结），`PhysLaw + TV` 是否仍在**无孤立像素合法命中率（Screened Hit）**、**连通率**、**跨频泛化**与**采样吞吐**上占据帕累托前沿？
2. **跨网络架构与跨生成范式通用性（Backbone- & Paradigm-Agnostic Plug-and-Play）**：将同一套干净态投影引导接入 `EXP-INV-089` 冻结的 **Flow Matching ODE（`unet_flow`, 50 步 Euler）** 与 **Diffusion Transformer（`dit_ddpm` / `dit_flow`, $8\times 8$ 图块）**（并以 `EXP-INV-027` 单步 `cvae` 为非迭代参照），能否复现一致的 `None → +Spectral（提命中）→ +Spectral+TV（提合法率 / 消 DiT 图块接缝）` 增益规律？
3. **高阶三谱与可微实空间拓扑律升级**：在线注入高阶壳层/三元组/四波三谱（`M2-HO` / `M2-HO-Tri`）、周期软 Minkowski 欧拉示性数与软颈宽（`M2-TopoDiff`）、`STE/Unbounded + TV` 及光滑覆盖裕量损失（`Smooth-Margin`），能否进一步推高合法命中率与平均开隙带宽？
4. **应用端交付流水线（独立列示，不与单次无筛采样混比）**：零 MPB 解析 `Best-of-N` 重排与双档周期形态学清理（Tier A：1 像素孤立岛/针孔；Tier B：周期 $3\times 3$ 开闭细颈清理）经**全量真实 MPB 复算**及 `r=128/192` + WSL `meep_env` 验收后，能否证明 `PhysLaw` 命中对几何清理稳健，而无正则像素代理更易引入高频孤立像素伪影？
5. **Wave 3 公平监督预算、同 TV 相位消融与中段轨迹分叉因果核验**：
   - **同标注预算对照（$N \in \{100, 200, 400, 800\}$ B3–B4 开发集晶胞，3 种子）**：在完全相同的 `v51` $(C_b, W_b)$ 开发子集与同一目标函数 Eq.~(5) 下训练周期卷积带隙回归代理（同时测试同权重 $\lambda_V=0.05$ 与调优 $\lambda_V$），与零神经网络训练的 `PhysLaw-Diff + TV` 在 `BAND DDPM` 与 `50-step Flow Matching` 上正面对比样本效率（并以 8,000 全布里渊区样本训练的 2.57M `global_local_band_operator_v1` 作为高预算上限参照）。
   - **同 TV / 同 $W^*$ 纯相位增益与中段轨迹梯度分叉**：在固定 $\lambda_V=0.05, W^*=0.06$ 下补齐 `TV-only`、`Filling (M0) + TV`、`Magnitudes (M1) + TV` 及 `M2_HO / HO-Tri + TV`（跨 `BAND DDPM`、`FREQ DDPM`、`Flow`）；并在中段轨迹（Flow $k=16$、DDPM $t=140$）固定中间态与后续噪声执行正向/反向频谱梯度、仅幅值梯度、等范数随机正交方向与仅 TV 的配对分叉真实 MPB 检验。
   - **同先验（50-step Flow）未见频率神经代理对照与 $15\times 15$ 加密布里渊区波矢网格复核**：在 4 个预留未见频率上补齐同先验 `Flow + 神经代理 (λ_V ∈ {0, 0.05, 1.50})` 与 `Flow + HO-Tri + TV`，并对 64 个代表及贴边命中样本执行 $15\times 15$（225 $\bk$ 点）对 $9\times 9$（81 $\bk$ 点）全布里渊区 MPB 收敛性及 WSL `meep_env` 独立验收。

## 受控变量与评价门禁

- 单种子超参/公式筛选严格限制在 **B3–B4 主频点（`0.44, 0.49`，种子 `20262381`）**；仅当无孤立像素合法命中率显著高于基线且连通率不退化时方可冻结晋级 3 种子。
- 预留未见频率（`0.27, 0.47, 0.46, 0.62`）严禁用于任何调参或选型。
- 所有原始生成掩膜与形态学清理后变动掩膜均执行完整 $9\times 9$ 全布里渊区 TE MPB（`r=64`）实算，保留闭隙与未命中分母；代表样本与贴边样本执行 `r=128/192` 及本地 WSL `Ubuntu` (`meep_env`) 独立复算。
