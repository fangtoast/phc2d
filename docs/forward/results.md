---
title: 正向预测结果
summary: 查询跨域测试与单域分支消融的主要结论。
page_type: landing
status: draft
audience: 研究使用者与项目维护者
owner: 研究生维护
last_reviewed: 2026-12-01
reading_time: 2 minutes
primary_layer: L3
---

<!--
  查询跨域测试与单域分支消融的主要结论。
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 正向预测结果


| 结论与条件 | 比较或验收门 | 决定与证据 |
|---|---|---|
| 冻结全谱 Global–Local 在新几何历史池按裕量选 64，找回 13 个粗命中的 11 个；全谱 ConvNeXt 找回 12 个 | 用前池 64 个随机标签做带边校正后，Global–Local 裕量 MAE 下降 17.9%，粗命中持平，已确认数由 4 至 5 | 在新母系按相同 MPB 预算复验 [迁移诊断](../results/forward/EXP-FWD-035-候选池迁移诊断.md) · [带边校准](../results/forward/EXP-FWD-036-跨池带边校准.md) |
| 单域分支消融中，普通完整模型的原域均值优于普通单支 | 容量对照改变排序，组件收益需结合模型规模 | 继续核对容量对照 [证据](../results/forward/EXP-FWD-032-单域分支消融.md) |
| 63 个冻结 seed 0 权重完成 756 个十二域评估组合 | K8、K10、K15 未用于训练或选模 | 按域比较冻结代理 [证据](../results/forward/EXP-FWD-023-七种训练制度十二域完整结果.md) |

[正向证据目录](../results/forward/README.md) · [连续查询历史结果](../results/query/README.md) · [物理场与 PINO](../results/field-physics/README.md)
