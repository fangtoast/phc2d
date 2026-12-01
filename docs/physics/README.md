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

物理验证从已有晶胞或有限阵列的几何、材料和入射条件出发，核对数值求解能支持哪些判断。MPB 为周期晶胞计算本征频率和带边。Meep 检查有限结构在指定激励下的响应，例如透射谱。

## 求解与判读

1. [MPB 与布里渊区](../概念/MPB与布里渊区.md)说明高对称路径与布里渊区采样各自支持的带边判断。
2. [Meep 有限阵列与散射](../概念/Meep有限阵列与散射.md)说明阵列尺寸、光源和监视器如何进入有限结构的响应计算。
3. [超算物理任务](../指南/超算物理任务.md)给出求解任务分片、汇合和完整性核对的流程。

已有逆向候选清单时，可直接按 [MPB 回放已有候选](../指南/MPB回放已有候选.md)复算并检查频谱。

## 结果与进展

从[当前结论](results.md)查看已核对的收敛条件和样本范围，再到[物理证据](../results/field-physics/README.md)追溯原批次。[研究规划](planning/README.md)记录仍待完成的数值或物理验证。

实现入口见[物理计算](../../src/phc2d/physics/__init__.py)、[求解器](../../src/phc2d/solvers/__init__.py)和[物理图集](../../src/phc2d/workflows/physics/__init__.py)。
