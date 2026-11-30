---
title: 物理验证
summary: 用 MPB 和 Meep 检查带隙与有限阵列响应。
page_type: landing
status: draft
audience: 研究使用者与项目维护者
owner: 研究生维护
last_reviewed: 2026-11-30
reading_time: 2 minutes
primary_layer: L3
---

# 物理验证

物理验证检查数值求解的收敛性、带隙标签和有限阵列响应。

[当前结论](results.md) · [总体计划](planning/README.md) · [物理证据](../results/field-physics/README.md) · [超算任务指南](../指南/超算物理任务.md)

已有逆向候选清单时，可按 [MPB 回放已有候选](../指南/MPB回放已有候选.md)复算。

实现入口包括 [物理计算](../../src/phc2d/physics/__init__.py)、[求解器](../../src/phc2d/solvers/__init__.py) 和 [物理图集](../../src/phc2d/workflows/physics/__init__.py)。
