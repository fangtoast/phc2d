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
| 单种子紧凑 Global–Local 的指定带边损失使验证集裕量 MAE 降低 18.63% | B4–B5 覆盖 0.57 的 6 个晶胞全部漏报，整谱 B2–B10 MRE 相对回退 1.26% | 在新候选池确认召回与排序 [试点结果](../results/forward/EXP-FWD-034-指定带边损失试点.md) |
| 单域分支消融中，普通完整模型的原域均值优于普通单支 | 容量对照改变排序，组件收益需结合模型规模 | 继续核对容量对照 [证据](../results/forward/EXP-FWD-032-单域分支消融.md) |
| 63 个冻结 seed 0 权重完成 756 个十二域评估组合 | K8、K10、K15 未用于训练或选模 | 按域比较冻结代理 [证据](../results/forward/EXP-FWD-023-七种训练制度十二域完整结果.md) |

[正向证据目录](../results/forward/README.md) · [连续查询历史结果](../results/query/README.md) · [物理场与 PINO](../results/field-physics/README.md)
