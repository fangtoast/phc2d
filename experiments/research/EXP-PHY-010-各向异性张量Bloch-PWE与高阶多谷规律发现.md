---
title: EXP-PHY-010 各向异性子像素张量 Bloch-PWE 与高阶多谷物理规律发现
summary: 针对 B4–B5 与 B7–B10 高多谷熵自由形态带隙，建立满足 Li 傅里叶因子化定理的 Ho-Chan-Soukoulis 各向异性张量可微 Bloch-PWE 与多波相位截断残差混合规律，并在 9 带对分组交叉验证、跨源迁移与二值边界翻转实算下验证机制。
page_type: experiment
status: draft
audience: 光子晶体物理、光学理论与生成式逆向设计研究者
owner: fangtoast
last_reviewed: 2026-12-25
primary_layer: L1
experiment_id: EXP-PHY-010
---

<!--
  Formal experiment specification for EXP-PHY-010.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-PHY-010 各向异性子像素张量 Bloch-PWE 与高阶多谷物理规律发现

## 研究问题

在 `EXP-PHY-009` 证实自由形态二维 TE 光子晶体在 `B4–B5`（$N_{\text{eff}}=5.98$）与 `B7–B10`（$N_{\text{eff}}=5.95\text{–}8.95$）因全布里渊区内点多谷极值切换导致单公式傅里叶相位律（`M2` / `M2_HO_TRI`）失效（`B4–B5` $R^2=0.076$，`B8–B9` $R^2=-0.035$）的基础上：
1. **Li 因子化界面跳跃与各向异性子像素张量修正**：在 $D_4$ 对称圆盘平面波基 $\mathcal{G}=\{|\mathbf{G}|^2\le R_G^2\}$ 下，将法向逆规则 $\eta_\perp=\langle\varepsilon\rangle_\sigma^{-1}$ 与切向 Laurent 规则 $\eta_\parallel=\langle\varepsilon^{-1}\rangle_\sigma$ 组合为协变 $2\times 2$ 子像素逆介电张量 $\mathbf{\Theta}(u)$，能否在不增加平面波维数的前提下系统消除标量 Laurent PWE 的界面频率正偏并显著提升 `B1–B10` 五折母系分组交叉验证 $R^2$？
2. **时间反演折叠多谷光滑包络与多波截断残差融合**：结合多温度 LogSumExp 包络、15 个 $D_4$ 波矢星轨道不变量与四波三谱 `M2_HO_TRI` 截断残差（`MV_HYBRID_TPWE`），能否闭合 `B4–B5` 与 `B6–B10` 的带宽预测与跨生成器零样本迁移鸿沟，并给出圆盘截断半径 $R_G^2\in\{13,18,25,36,49\}$ 随能带阶次的收敛标度律？
3. **高阶带对二值边界翻转梯度保真度**：无简并奇异性的 Hellmann–Feynman 解析梯度在 `B4–B5`、`B7–B8` 与 `B8–B9` 的离散二值边界像素翻转干预上，经全布里渊区真实 TE MPB 复算（及本地 WSL `Ubuntu` `meep_env` 独立复核）后，能否显著提高真实开隙展宽率（$\Delta W_{\text{MPB}}>0$）与目标覆盖命中率？

## 受控变量、门控与预算

- 严格沿用 `v51` 开发集（每带对 800 晶胞，5 折母系分组隔离 CV，严禁触碰封存频率窗口）与 `EXP-INV-034` 独立跨源开隙集。
- 梯度干预在 `B4–B5`（$f^*=0.59$）、`B7–B8`（$f^*=0.59$）与 `B8–B9`（$f^*=0.80$）的固定 48 像素边界预算下同起点对比 `No-edit`、`Random`、`M2_HO_TRI` 与 `MV_HYBRID_TPWE`。
- 预算上限：N56 $\le 0.3$ GPU 卡时，M9 $\le 30$ CPU 核时，本地 WSL `meep_env` $\le 15$ 分钟。
