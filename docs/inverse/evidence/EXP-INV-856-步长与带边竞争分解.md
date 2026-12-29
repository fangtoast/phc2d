---
title: EXP-INV-856 步长与带边竞争分解
summary: 共同网格重选对少数起点的跨步长位置响应影响突出，315 与 215 的第三带峰发生相反切换。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-856
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 步长与带边竞争分解
dataset_scope: 855 开发组，固定原样峰谷、293 点重选与局部细化的有限元分解。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-856_202612212219
---

# 步长与带边竞争分解

位置效应指近点方案减远点方案的两带边中点差。比较二十四点与四点时，增加和移除各 360 例中，分别有 18 和 13 例的共同网格重选修正绝对值超过 1e−12。相对固定原样峰谷，重选后对最终变化的平均绝对误差从 6.94 降至 0.17、从 2.88 降至 0.69，单位为归一化频率百万分之一。两方向降幅的组重抽区间分别为 [1.95, 14.57] 和 [0.43, 4.65]。

315 增加二十四点的远点方案第三带峰由 Γ 转到 X，位置效应的跨步长变化由固定位置的 +34.99 变为 −928.54。四种状态均闭隙。215 移除二十四点的近点方案第三带峰由 X 转到 Γ，变化由 −6.82 变为 +251.88，四种状态均开隙。两例第四带谷保持在 M。这里只能说明极值竞争改变了响应，尚不能认定模态交换或通用几何成因。下一步检查原始竞争频差与位置贡献。

[峰谷位置及频率](../../../runs/20261221/EXP-INV-856_202612212219/locations.csv)

[逐例](../../../runs/20261221/EXP-INV-856_202612212219/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-856_202612212219/verified.sha256)

[方案](../../../experiments/research/EXP-INV-856-步长与带边竞争分解.md) · [统计](../../../runs/20261221/EXP-INV-856_202612212219/metrics.json)
