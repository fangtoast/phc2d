---
title: 物理验证总体计划
summary: 按数值收敛、候选复算和有限阵列响应安排验证。
page_type: plan
status: draft
audience: 研究使用者与项目维护者
owner: 研究生维护
last_reviewed: 2026-11-30
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-30
superseded_by: null
related_results: [docs/results/field-physics/EXP-PHY-007-validation带隙标签门.md]
---

# 物理验证总体计划

2026-12-26 完成[开发集窄隙复核](../../forward/evidence/EXP-PHY-011-共同漏判窄隙复核.md)。按[正向计划](../../forward/planning/正向模型重构计划.md)分别记录固定采样与精化标签。

[EM0 结果](../../results/field-physics/EXP-PHY-013-有限阵列功率与阻带.md)为 94/96 全频通过。两个 5×5 圆孔未通过，EM1 暂缓。

EM0（[EXP-PHY-013](../../../experiments/research/EXP-PHY-013-有限阵列四通道功率与阻带标度.md)）随 F2 开展。48 个分层结构在 5×5、9×9 阵列上各测 32 个频点，空场入射归一，反射面扣除入射场。无损时每频点要求 |T + R + S_side − 1| ≤ 0.01，各通量比 ≥ −0.001。吸收由收支剩余估计，不用残差自身证明守恒。复核 Yee 电场重构、阻带深度与无限晶胞带隙的关系。EM1 待核时实测和另行审批。

目标是确定计算结果在指定结构和数值设置下是否稳定，并验证需要研究有限器件响应的候选。

| 阶段 | 工作与交付物 | 当前状态 |
|---|---|---|
| 数值收敛 | 检查分辨率和带边采样，形成标签验收 | [EXP-PHY-007](../../results/field-physics/EXP-PHY-007-validation带隙标签门.md) 未通过标签门 |
| 候选复算 | 用 MPB 复算逆向候选并记录目标与求解设置 | 按具体逆向实验执行 |
| 有限阵列响应 | 对需要器件响应的问题使用 Meep，保存近远场结果 | [有限阵列结果](../../results/field-physics/full_cell_dual_lane_meep_scattering_20260806.md) |

当前待办是核查带边采样和分辨率稳定性，形成可复核的标签门结果。各次试验启动时再补充具体协议。
