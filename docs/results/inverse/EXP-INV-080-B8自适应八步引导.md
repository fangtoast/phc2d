---
title: EXP-INV-080 B8 自适应八步引导
summary: 八对中三对可分辨改善，两个原命中只保留一个，停止扩展。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-12
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-080
evidence_level: solver_replay
evidence_date: 2026-12-12
evidence_scope: 八对同噪声定向诊断与两张独立重放
dataset_scope: EXP-INV-072 训练种子 20262383
author: fangtoast
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261212/EXP-INV-080_202612121115
---

# EXP-INV-080 B8 自适应八步引导

**停止扩展自适应引导。** 只有 3/8 对的 MPB 裕量改善超过两倍两端误差之和，低于[预定的四对](../../../experiments/research/EXP-INV-080-B8自适应八步引导.md)。两个原确认解只保留一个。两个编号的独立重放均复现了新带边，最大差为零。[验收结果](../../../runs/20261212/EXP-INV-080_202612121115/results.json)

| 目标 | 编号 | 相对固定 4+4 的裕量变化 | 新判定 |
|---|---:|---:|---|
| 0.76 | 8 | +0.005262 | 新命中 |
| 0.76 | 29 | −0.005456 | 带隙偏低 |
| 0.76 | 1 | −0.000267 | 数值未收敛 |
| 0.76 | 63 | −0.003439 | 原命中变为闭隙 |
| 0.80 | 10 | −0.004297 | 闭隙 |
| 0.80 | 24 | +0.003713 | 新命中 |
| 0.80 | 42 | +0.001447 | 可分辨改善，带隙仍偏高 |
| 0.80 | 1 | −0.000143 | 保留命中 |

[逐对证据](../../../runs/20261212/EXP-INV-080_202612121115/pairs.csv)使用相同初始噪声和后验随机流，固定引导的八张对照均复现。0.76 的 63 号从共同末步起点出发，自适应规则八次都没有接受编辑，与固定引导终点相差 45 个像素。其裕量从对照的 +0.001809 降至 −0.001629。[逐步修改记录](../../../runs/20261212/EXP-INV-080_202612121115/selection.json)表明，在代理上保护已开带隙不能保证保住另一种引导得到的物理解。

八张按原失效状态选取，不能由此估计新噪声生成率。本次使用 8.054 分配 CPU 小时和 0.138 卡时。停止 P2，转入[历史编辑对恢复](../../../experiments/research/EXP-INV-081-历史几何编辑对恢复.md)。
