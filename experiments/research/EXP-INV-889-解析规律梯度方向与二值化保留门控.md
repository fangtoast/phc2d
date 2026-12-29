---
title: EXP-INV-889 解析规律梯度方向与二值化保留门控
summary: 通过离线回放 EXP-INV-169 与准备 64 个独立开发起点清单，验证可微解析规律（STE + 阻尼双谱 + 有界损失）的方向一致性与 M9 物理求解准入。
page_type: experiment
status: draft
audience: 光子晶体研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-23
primary_layer: L3
experiment_id: EXP-INV-889
---

# EXP-INV-889 解析规律梯度方向与二值化保留门控

## 研究问题

冻结自 `EXP-INV-888` 的纯可微解析规律（`M2`：`AnalyticLawSpec` + 阻尼归一化三频双谱 + 温控软二值化/STE + 有界目标与信赖域损失）能否：
1. 在 `EXP-INV-169` 归档的 32 组真实相位干预上准确判别带宽变化方向？
2. 在 64 个独立开发起点上，相对无引导、随机方向、仅填充率、仅幅值与相角打乱负对照取得一致的物理改善方向？
3. 在从连续灰度估计映射到最终二值掩膜后保留有效梯度收益？

## 硬门控定位

本实验是进入 `EXP-INV-890`（PhysLaw-Diff 大规模扩散引导）的**唯一前置硬门控**：
- **本地阶段（零 MPB/GPU 消耗）**：完成 `EXP-INV-169`（32 组 / 96 编辑）解析规律方向离线回放、STE/soft 连续→二值梯度一致性检验，并冻结 64 个独立开发起点及 8 种方法（Random / Filling / Amplitude / M2 Full Law / Shuffled-Phase / CNN Gradient / Field Energy / Finite Difference）的 M9 提交清单。
- **M9 阶段（待用户审阅预算后提交）**：先做 16 起点代表性计时，再按 ≤ 500 分配 CPU 核时预算运行全量 64 起点验证。若 Full Law 相对随机与纯幅值无稳定净改善或二值化坍塌，暂停 P4 并先诊断规律域/STE 温度/信赖域。
