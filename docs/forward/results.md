---
title: 正向预测结果
summary: 查询跨域测试与单域分支消融的主要结论。
page_type: landing
status: draft
audience: 研究使用者与项目维护者
owner: 研究生维护
last_reviewed: 2026-11-30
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

1. 七种训练制度下，63 个冻结 seed 0 权重完成了全部 756 个十二域评估组合。K8、K10 和 K15 未用于训练、验证或选模，比较反映冻结代理在这些域上的预测表现。[十二域完整结果](../results/forward/EXP-FWD-023-七种训练制度十二域完整结果.md)
2. 单域分支消融中，普通完整模型的原域均值优于普通单支。容量对照会改变这一排序，组件本身的收益仍需结合模型规模解释。[单域分支消融](../results/forward/EXP-FWD-032-单域分支消融.md)

[正向证据目录](../results/forward/README.md) · [连续查询历史结果](../results/query/README.md) · [物理场与 PINO](../results/field-physics/README.md)
