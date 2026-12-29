---
title: EXP-INV-088 生成解等价审计
summary: 81 批原始生成中，71 批含确认解，增加两相几何筛查后剩 66 批。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-13
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-088
evidence_level: solver_replay
evidence_date: 2026-12-13
evidence_scope: EXP-INV-034 原始生成与密集 MPB 状态
dataset_scope: EXP-INV-034 原始生成与密集 MPB 状态
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/从几何编辑到可控逆向设计.md
planning_sync: completed
source_artifacts:
  - runs/20261213/EXP-INV-088_202612132214
---

# 生成解等价审计

**81 批原始生成中，71 批含确认解，增加两相几何筛查后剩 66 批。**

5,184 个原始输出中有 1,185 个确认命中。每批独立消除周期平移和方形旋转镜像等价后，仍为 1,185 个。该结果限于批内严格等价，尚不能推算独立母系或拓扑类别数。

采用两相各连通分量至少 4 像素、半径 1 像素的周期开运算各相移除比例不超过 1% 的探索条件，剩 732 个命中。与批内重复相比，细小几何特征更值得优先研究。筛查只刻画栅格几何，制造扰动后的物理覆盖需要另算。

与 v51 开发集 7,200 张晶胞比较，1,185 个命中解中没有严格周期等价复制。对材料与空隙分别统计四邻域路径绕晶胞的独立方向数，50 批有两种以上贯通组合，几何筛查后仍有 46 批。该组合是粗分类，同一组合可以包含多种拓扑。[逐解贯通与复制检查](../../../runs/20261213/EXP-INV-088_202612132214/winding.csv)

空隙相有 214 个样本含微小连通分量，250 个开运算损失超限，材料相分别为 97 和 4。四类可重叠。下一步重点比较生成模型对小孔和细空隙的影响。[逐批结果](../../../runs/20261213/EXP-INV-088_202612132214/batches.csv)

[汇总证据](../../../runs/20261213/EXP-INV-088_202612132214/metrics.json) · [研究路线](../planning/从几何编辑到可控逆向设计.md)


[审计协议](../../../experiments/research/EXP-INV-088-多解审计.md)
