---
title: EXP-INV-944 A-P1 无扩散工艺约束三场景鲁棒拓扑优化基线
summary: 在不使用扩散/流生成模型的前提下，通过 10 批独立起点簇配对实验建立 Eikonal 水平集链式回传的三场景鲁棒拓扑优化（AB-1）强基线，在 B2–B3（悬膜与 SiO2 BOX 双包层）、B3–B4 与 B4–B5（Tier-EBL 及 Tier-Foundry 双工艺档位、附 3D 光锥上沿约束）上系统检验双端点漂移目标、对称性破缺（相对 AB-5-TO）及三维 220 nm SOI 光锥存活率。
page_type: experiment
status: draft
audience: 光子晶体逆向设计、微纳制造与物理验证研究者
owner: fangtoast
last_reviewed: 2026-12-29
primary_layer: L3
experiment_id: EXP-INV-944
---

<!--
  Formal experiment specification for EXP-INV-944 (Line A Phase P1).
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-944：无扩散工艺约束三场景鲁棒拓扑优化基线（A-P1）

## 研究问题

在引入任何学习得到的扩散/流匹配先验（`A-P2/P3`）之前，必须先建立一个真正公平且难以击败的无扩散物理优化强基线，并回答三项核心问题：
1. **自由形态鲁棒优化 vs 经典参数模板（`AB-1` vs `AB-0`）**：在独立硬 DRC（`Tier-EBL` $60/70/35\ \text{nm}$ 与 `Tier-Foundry` $120/140/70\ \text{nm}$，$\Delta r = \pm 10\ \text{nm}$，三工况双方向周期贯通 `winding_rank == 2`）约束下，无扩散自由形态三场景鲁棒拓扑优化（`AB-1`）在 10 批独立起点簇上的 `0-DRC` 真实 MPB 三场景共同相对带隙 $R_{\mathrm{common}}$ 是否可重复地超越圆孔、方孔、圆角细桥环、角心双圆孔与斜交脉络等经典对称模板（`AB-0`）？
2. **双端点漂移抑制 vs 单工况标称优化（`AB-1` vs `AB-1-Nom`）及对称性破缺净收益（`AB-1` vs `AB-5-TO`）**：严格对齐每次优化的唯一各向异性 Bloch-PWE 本征求解次数（`OperatorCallLedger = 288` 次/簇）与相同配对起点簇，直接优化双端点嵌套共同带隙 $U_{\mathrm{dilate}} - L_{\mathrm{erode}}$ 能否显著降低刻蚀漂移吞噬比 $(\Delta L_{\mathrm{erode}} + \Delta U_{\mathrm{dilate}})/G_{\mathrm{nom}}$ 并提高 $R_{\mathrm{common}}$？打破 $p4m$ 八重对称性相对同预算 $p4m$ 约束组（`AB-5-TO`）在哪些带对产生统计显著收益？
3. **三维 220 nm SOI 光锥上沿锚定有效性**：沿用 `EXP-INV-943` 的光锥筛选思路，将目标改为刻蚀状态的上带边（$U_{\mathrm{erode}} \le U_{\max}$）后，`B4–B5`（悬空硅膜，$U_{\max}=0.63$）与 `B2–B3`（$\text{SiO}_2$ 底衬，$U_{\max}=0.45$）的自由形态 `0-DRC` 冠军能否消除三维辐射泄漏并在 220 nm SOI 光锥以下保住宽导模带隙？

[EXP-INV-943](../../docs/inverse/evidence/EXP-INV-943-现有冠军漂移分解与三维SOI光锥诊断.md) 对悬膜 B4–B5 和底衬 B2–B3 建议的标称上沿分别为 0.64 和 0.46。本草案改用刻蚀状态的 0.63 和 0.45。[优化器](../../src/phc2d/inverse/search/constrained_robust_to.py) 对平滑上沿超限施加软惩罚。[候选排序](../../src/phc2d/workflows/inverse/fabphys_p1_baseline.py) 在超出目标 0.015 后扣分，汇总字段 `champion_below_2d_ceiling_target` 另用 0.03 的容差。三维导模存活情况仍由 MPB 复核。

## 任务矩阵、基线与受控变量

- **五项锁定评测任务**（$\lambda_0 = 1550\ \text{nm}$，二维对标介电常数 `1/11.4`，三维 220 nm SOI $\varepsilon_{\mathrm{Si}} = 12.1$）：
  1. `T1_B2B3_EBL_AIR`：`B2–B3`，$a = 720\ \text{nm}$，`Tier-EBL`，$U_{\max} = 0.65$，3D 空气悬空膜复核；
  2. `T2_B2B3_EBL_BOX`：`B2–B3`，$a = 720\ \text{nm}$，`Tier-EBL`，$U_{\max} = 0.45$，3D $\text{SiO}_2$ 底衬（$n_{\mathrm{clad}} = 1.444$）复核；
  3. `T3_B3B4_EBL_AIR`：`B3–B4`，$a = 730\ \text{nm}$，`Tier-EBL`，$U_{\max} = 0.65$，3D 空气悬空膜复核；
  4. `T4_B4B5_EBL_LC`：`B4–B5`，$a = 960\ \text{nm}$，`Tier-EBL`，$U_{\max} = 0.63$，3D 空气悬空膜复核；
  5. `T5_B4B5_FOUNDRY_LC`：`B4–B5`，$a = 960\ \text{nm}$，`Tier-Foundry`（$120/140/70\ \text{nm}$ DUV 级），$U_{\max} = 0.63$，3D 空气悬空膜复核。
- **配对起点与严格算子预算对齐**：每个任务设 `10` 个独立起点簇（`cluster 0..9`），每簇由 4 类程序化合法流形（高斯随机场、周期 Voronoi、环面谐波、扭曲孔阵）各采 1 个 `0-DRC` 初值（共 `40` 条轨迹/方法/任务）。`AB-1`（`36` 步 $\times 2$ 工况）、`AB-1-Nom`（`72` 步 $\times 1$ 工况）与 `AB-5-TO`（`36` 步 $\times 2$ 工况，$p4m$ 投影）每簇均精确消耗 `288` 次 Bloch-PWE 算子调用，簇内仅用零 MPB 的三场景张量包络挑选 `0-DRC` 簇首送入真实全布里渊区二维 TE MPB。
- **硬 DRC 分母纪律**：分别报告零后处理原始掩膜硬 DRC 通过率（`raw_0drc_pass_rate`）与流形形态学合法化后硬 DRC 通过率（`projected_0drc_pass_rate`），未通过硬 DRC 的结构在 `0-DRC` 统计中计 `0.0`，不剔除分母。

## 接受门控与停止条件

**草案与实现有两处待核对。** 当前脚本按胜出任务总数判定 P1-1，尚未单独核对两种工艺档位是否均有胜出。P1-2 的代码阈值为 0.0025，协议要求为 0.0015。正式判定前须按下列条件逐项复核，不能仅凭脚本汇总标记认定通过。

1. **Gate P1-1（超越经典模板与双档位合规）**：在至少 3 个任务（含 `Tier-EBL` 与 `Tier-Foundry`）上，`AB-1` 的 `0-DRC` 最佳与 10 簇均值 $R_{\mathrm{common}}$ 超过同档位四族经典模板最优（`AB-0`），且全部单调分解恒等式 100% 成立。
2. **Gate P1-2（双端点鲁棒目标有效性与性能标尺冻结）**：在 10 簇配对比较中，`AB-1` 的共同带隙均值及 95% 配对自助置信区间优于同预算单工况标称优化 `AB-1-Nom`，并完成相对 `AB-5-TO` 的对称破缺效应量化、多分辨率（`r=128, k=9/13`）收敛复核（带边变化 $\le 1.5\times 10^{-3}\ a/\lambda$）与精确核时/卡时标尺记录。
3. **Gate P1-3（三维 220 nm SOI 光锥存活验证）**：施加光锥上限后，`T4_B4B5_EBL_LC`（悬空硅膜）与 `T2_B2B3_EBL_BOX`（$\text{SiO}_2$ 底衬）的 `AB-1` `0-DRC` 冠军在三维 220 nm SOI MPB 下成功避免 `EXP-INV-943` 中的上带光锥泄漏，保住正导模带隙。
4. **资源与停止上限**：WSL `Ubuntu` `meep_env` + 本地 RTX 5090，硬停止预算上限 `≤ 0.5 GPUh` + `≤ 4.0 CPU 核时`（墙钟 `≤ 1800 s`，远低于路线图 `A-P1` `8 GPUh + 180 核时` 限额）。
