---
title: 逆向设计
summary: 从指定带对和工作频率出发，查找晶胞生成、已有结构优化及其 MPB 复核结果。
page_type: landing
status: draft
audience: 光子晶体研究者与实验复现者
owner: 研究生维护，导师审阅科学判断
last_reviewed: 2026-11-30
reading_time: 1 minute
primary_layer: L1
---

<!--
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 逆向设计

给定相邻两条能带和一个工作频率，能否找到晶胞，让带隙覆盖这个频率？如果只指定带对，目标是在相同候选数内找到更宽的相对带隙。模型可以从噪声生成新晶胞，也可以从已有晶胞出发修改孔形。两条路线都用 MPB 重新计算最终几何的带边。

| 我想查什么 | 去哪里 |
|---|---|
| 指定频率后怎样生成或修改晶胞 | [两条设计方法与物理判据](methods/README.md) |
| 手头已有候选清单，怎样复算能带 | [MPB 回放已有候选](../指南/MPB回放已有候选.md) |
| 当前要解决哪个问题，哪些比较已经完成 | [逆向研究规划](planning/README.md) |
| 九个带对能做到什么，调频和物理反馈的效果如何 | [三项研究结论](results.md) |
| 按实验编号查候选数、求解协议与运行记录 | [按编号查实验](results.md#inverse-evidence-index) |
