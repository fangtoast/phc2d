---
title: EXP-PHY-009 自由形态光子晶体多波 Bragg 微扰与环面能带拓扑机制验证
summary: 建立平面波二阶 Schrieffer-Wolff 三波双谱微扰理论、实空间环面同调/Minkowski 对偶以及倒空间电能量反转、Wilson-loop Zak 相位与高阶多谷相变边界的定量验证。
page_type: experiment
status: draft
audience: 光子晶体物理与理论研究者
owner: fangtoast
last_reviewed: 2026-12-24
primary_layer: L1
experiment_id: EXP-PHY-009
---

# EXP-PHY-009 自由形态光子晶体多波 Bragg 微扰与环面能带拓扑机制验证

## 研究问题

1. **二阶 Schrieffer–Wolff 双谱微扰对应性**：在二值自由形态二维 TE 光子晶体中，平面波展开二阶简并微扰导出的 **TE 旋度偏振投影三波环路不变量**是否与经验拟合的三波双谱相位权重一致，并解释各带对（B1–B5）主导三元组的阶次跃迁？
2. **实空间环面逾渗同调与软 Minkowski 近似**：可微方格软欧拉示性数 $\tilde{\chi}(u)$ 与多尺度软腐蚀/开运算颈宽特征能否在离线分组交叉验证与跨源迁移上逼近离散环面同调缠绕秩 `winding_rank`（闭合 `M2 → M5` 的解释力缺口）？
3. **倒空间能带反转（Band Inversion）、Zak 相位与高阶多谷相变界**：
   - 双谱相位正向/反向配对干预（`EXP-INV-891` 及对称截面形变）开隙时，上下带边是否伴随系统的**介质电能量集中度反转 $\Delta f_\varepsilon = f_{\varepsilon,b} - f_{\varepsilon,b+1}$**，并在对称子流形上对应 **Wilson-loop 向量 Zak 相位 $(\theta_x, \theta_y)$ 的 $0 \leftrightarrow \pi$ 跃迁**？
   - B7–B10 上低阶频谱规律跨源失效是否源于全布里渊区**竞争极值多谷数目 $N_{\text{valleys}}$ 与谷熵 $S_{\text{valley}}$** 的急剧跃升？

## 验收与适用范围

- 生成实验仅引用本实验核验的二阶 Bragg 干涉命题。完整微扰推导、环面同调对偶与能带拓扑相图作为独立物理研究证据归档。核心场与谱计算在 WSL `Ubuntu` (`meep_env`) 下完成验收。
