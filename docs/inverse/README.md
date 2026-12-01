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

逆向设计把带对和工作频率转化为候选晶胞。给定频率时，检查它是否落在两条相邻能带的带边之间。只给定带对时，在相同候选预算下比较可获得的相对带宽。

输入可以是目标带隙，也可以同时提供要修改的初始晶胞。输出包括候选几何和代理频谱。入选几何经 MPB 复算后，可按约定的波矢采样和分辨率检查实际带边。

## 目标与方法

1. [带隙目标与两条设计路线](methods/README.md)用 B4–B5 的目标频率解释带边判据，再说明条件生成和从已有晶胞优化分别需要哪些输入。
2. [候选生成与排序原理](../方法/逆向设计与物理回放.md)解释如何从同一目标得到多种结构，如何筛选、排序和核对候选。
3. [生成与排序候选（V2）](../指南/逆向候选与回放.md)沿用 V2 目标频谱与配套数据，生成供后续回放使用的候选清单。

## 复算与进展

1. 已有候选清单时，直接按 [MPB 回放已有候选](../指南/MPB回放已有候选.md)复算并核对产物。
2. [当前结论](results.md)汇总九带对、调频和物理反馈的结论与适用范围。
3. [实验证据](evidence/README.md)提供批次和求解记录入口，也可[按实验编号查结果](results.md#inverse-evidence-index)。
4. [逆向研究规划](planning/README.md)说明两条路线各自的阶段、阻塞与下一步。
