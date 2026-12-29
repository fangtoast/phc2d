---
title: EXP-INV-943 A-P0 现有冠军漂移分解、界面梯度一致性与三维 SOI 光锥可行性诊断
summary: 在独立硬 DRC（Tier-EBL / Tier-Foundry）与 ±10 nm 亚像素刻蚀偏移合同下，对 EXP-INV-111 九带对冠军与经典几何模板执行精确带边漂移分解，验证亚像素各向异性界面梯度相对标量 PWE 与朴素 |E|² 的真实 MPB 方向保真度，并测定 B1–B6 在 220 nm SOI（悬空硅膜 vs SiO2 底衬）下的三维光锥以下导模存活边界与有限层 Meep 功率归一化阻带。
page_type: experiment
status: draft
audience: 光子晶体逆向设计、微纳制造与物理验证研究者
owner: fangtoast
last_reviewed: 2026-12-28
primary_layer: L3
experiment_id: EXP-INV-943
---

<!--
  Formal experiment specification for EXP-INV-943 (Line A Phase P0).
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-943：现有冠军漂移分解、界面梯度一致性与三维 SOI 光锥可行性诊断（A-P0）

## 研究问题

在启动 A 线大规模鲁棒拓扑优化（`A-P1`）与无标签工艺流形生成（`A-P2/P3`）之前，必须通过真实全布里渊区 MPB、三维有限厚度平板 MPB 与功率归一化 Meep 实算回答三项前置可证伪问题：
1. **失效机制精确归因**：在锚定通信波长 $\lambda_0 = 1550\ \text{nm}$、刻蚀偏差 $\Delta r = \pm 10\ \text{nm}$ 及两档公开工艺硬 DRC（`Tier-EBL`: $60/70/35\ \text{nm}$；`Tier-Foundry`: $120/140/70\ \text{nm}$）下，`EXP-INV-111` 自由形态冠军相对经典对称模板（圆孔、方孔、带桥圆环）的共同带隙损失究竟由几何断桥/DRC 违例主导，还是由嵌套单调分解 $G_{\mathrm{common}} = G_{\mathrm{nom}} - \Delta L_{\mathrm{erode}} - \Delta U_{\mathrm{dilate}}$ 中的整体带边频移主导？
2. **界面物理梯度保真度**：在独立生成的 `0-DRC` 自由形态晶胞上，双端点子像素各向异性多谷张量梯度（`Aniso-TPWE-Drift`）对真实 MPB 三场景共同带隙变化 $\Delta G_{\mathrm{common}}$ 的方向符号一致率与单步边界修改净收益，是否显著优于标量 Laurent PWE、朴素各向同性体素 $|\mathbf{E}|^2$ 及等面积随机边界修改？
3. **二维到三维 220 nm SOI 光锥生存窗口**：将 `B1–B2` 至 `B5–B6` 冠军与经典圆孔映射至 $\lambda_0 = 1550\ \text{nm}$ 的 $h = 220\ \text{nm}$ 硅膜（$\varepsilon_{\mathrm{Si}} = 12.1$），在 **空气悬空硅膜（$n_{\mathrm{clad}}=1.0$）** 与 **$\text{SiO}_2$ 底衬（$n_{\mathrm{clad}}=1.444$）** 两种真实三维包层下，哪些带对能保持光锥（$\omega < |\mathbf{k}_\parallel|/n_{\mathrm{clad}}$）以下的导模带隙？

## 基线与受控变量

- **几何与对比度对齐**：`EXP-INV-111` 九个自由带对锁定晶胞（校验 `cells.npz` 原始 SHA-256）与同分辨率（`128×128` Eikonal 重标定周期 SDF）圆孔、方孔、带桥环参数扫频最优解，统一在 `1/8.9` 与 `1/11.4` 同套时间反演折叠全布里渊区波矢网（含高对称点 $\Gamma, \mathrm{X}, \mathrm{M}$）求解，核心带对追加 `r=128` 分辨率核查。
- **梯度对照**：18 个独立种子（`20268970..20268987`）`Tier-EBL` 合规自由形态起点（`B2–B3`、`B4–B5`、`B5–B6` 各 6 个），固定 24 边界像素修改预算，同起点配对比较 `Aniso-TPWE-Drift`、`Scalar-Iso-PWE`、`Naive-E2` 与 `Random-Boundary`。
- **三维与全波验证**：3D MPB 统一超胞高度 $L_z = 3.5a$，分别运行对称悬空膜 `zeven` 与非对称 $\text{SiO}_2$ 底衬全矢量中面 TE 分类；10 周期条带功率归一化 Meep 统一空场基准并核查无损频段功率收支残差。

## 接受门控与停止条件

1. **Gate P0-1（硬 DRC 与单调分解）**：所有嵌套三场景实算满足 Rayleigh 单调性审计（容差 $5\times 10^{-5}\ a/\lambda$），完整交付两档 DRC 通过状态及经典几何三场景共同带隙基准表。
2. **Gate P0-2（界面梯度准入预检）**：`Aniso-TPWE-Drift` 在正反配对边界干预上的真实 MPB $\Delta G_{\mathrm{common}}$ 符号一致率 $\ge 80\%$，且平均真实 $\Delta R_{\mathrm{common}}$ 优于 `Naive-E2` 与 `Random-Boundary`。
3. **Gate P0-3（三维光锥与全波守恒）**：明确划分 220 nm SOI 悬空膜与 BOX 衬底下的存活带对与泄漏带对；Meep 空场归一化无损频段功率平衡最大残差 $\le 1.5\%$。
4. **预算上限**：本地 WSL `Ubuntu` (`meep_env`) 6 进程并行，墙钟上限 `≤ 300 s`（`< 0.5` CPU 核时，远低于 `90` 核时阶段预算上限）。
