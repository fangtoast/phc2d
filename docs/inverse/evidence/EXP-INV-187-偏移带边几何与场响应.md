---
title: EXP-INV-187 偏移带边几何与场响应
summary: 三个案例的边界较短、对角谐波差较大，周期连通性没有统一模式。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-187
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 偏移带边几何与场响应
dataset_scope: 182 三例及各自十个匹配对照的固定波矢有限元
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-187_202612191534
---

# 偏移带边几何与场响应

三个案例均有较短的归一化材料边界和较大的对角一阶谐波差。后者是两个对角方向 (1,1) 与 (1,−1) 的归一化掩膜傅里叶幅值之差的绝对值。表内斜线右侧为各自十个匹配对照的中位数。

| 索引 | 周期边界长度 | 对角谐波差 | 空气与介质贯通秩 | 128 有限元竞争值 |
|---|---:|---:|---:|---:|
| 206 | 4.6875 / 5.2656 | 0.0887 / 0.0299 | 0、2 | 0.008685 |
| 774 | 3.9063 / 5.1875 | 0.0309 / 0.0177 | 1、1 | 0.000473 |
| 776 | 2.8750 / 4.7500 | 0.0761 / 0.0308 | 2、0 | 0.002192 |

竞争值是偏移点比原参考点的 B3 上升量或 B4 下降量。两级有限元均复现正值。774 的两级结果均低于 0.0005，与 183 的 MPB 超差判断有分歧。按偏移点与参考点的同带场响应差加权，边界邻域的介质占比在三个结构中分别为 0.572、0.518、0.521，对照中位数为 0.559、0.565、0.496。相对方向不统一。

对角差在各组分别高于 9、7、10 个对照。按多个指标事后筛选，不能认定它引起偏移。下一步固定编辑面积、编辑间周长和拓扑后比较响应。206 为闭隙结构，所述偏移不代表新增开隙。

M9 首四组单进程与四进程均一致，用时 0.293 和 0.097 秒，后续八进程单线程。共分配 8 核 40 秒。WSL Ubuntu meep_env 核验 66 组两点场、掩膜、能量和竞争值。

[方案](../../../experiments/research/EXP-INV-187-偏移带边几何与场响应.md) · [逐例](../../../runs/20261219/EXP-INV-187_202612191534/cases.csv) · [统计](../../../runs/20261219/EXP-INV-187_202612191534/metrics.json) · [核验](../../../runs/20261219/EXP-INV-187_202612191534/verification.log)
