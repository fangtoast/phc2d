---
title: EXP-INV-890 PhysLaw-Diff 规律引导扩散生成与消融
summary: 复用冻结的 Gap-Only 与 Frequency-Conditioned 周期 U-Net，通过可微解析规律引导 (G0..G4, G6) 及 CNN 代理对照完成主实验 Table 1-4。
page_type: experiment
status: draft
audience: 光子晶体研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-23
primary_layer: L3
experiment_id: EXP-INV-890
---

# EXP-INV-890 PhysLaw-Diff 规律引导扩散生成与消融

## 研究问题

在零模型重训条件下，将 `EXP-INV-888` 冻结的可微解析规律（`M2`：填充率 + 壳层幅值 + 阻尼归一化双谱相位）以温控 STE + 有界目标损失 + 信赖域约束注入扩散去噪后：
1. **零标签王炸对照（Gap-Only U-Net + PhysLaw）**：完全屏蔽网络频率标签输入（`EXP-INV-034` 的 `pair_2026238{1,2,3}.pt`），仅靠注入 `M2` 解析规律引导，能否精准将 B3–B4 带隙调控到 `0.44`、`0.49`？
2. **消融验证（`G0..G4, G6`）**：在相同初始采样噪声与三种子下，`G3`（完整 M2）相对 `G0`（无引导）、`G1`（仅填充率）、`G2`（填充率+幅值）、`G4`（相角打乱负对照）及 `G6`（+周期 TV 平滑）是否显著提升真实 MPB 目标命中率、相对带宽与中心频率误差？
3. **跨带对扩展**：覆盖正式主线 `B1–B2` 至 `B4–B5`。

## 隔离与评价规则

- 全部原始未筛选候选必须进入 MPB 物理验证（保留闭隙、未命中与未判定计数）。
- 严格封存 8 个 `reserved_requests` 频率（仅在 `EXP-INV-892` 全部冻结后解封）。
- 正式结果同时报告 GPU 采样耗时、引导开销、每个有效解求解成本及周期 $D_4$ 去重后的有效多样性。
