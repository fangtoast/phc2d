---
title: EXP-INV-098 混合搜索能否推高上限
summary: 两轮搜索结束后，两种材料的入围首位经加密复算为 23.77%、32.06%。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-14
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-098
evidence_level: solver_replay
evidence_date: 2026-12-14
evidence_scope: 两轮各材料 256 个扰动提案、8 个密集名额。
dataset_scope: 正方晶格 TE B2–B3，64×64 二值晶胞，检索限于 v51 开发集
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261214/EXP-INV-098_202612141632
---

# EXP-INV-098 混合搜索能否推高上限

**两轮搜索结束后，两种材料的入围首位经加密复算为 23.77%、32.06%。**

每轮按全区 MPB 相对带隙选 16 个几何不同的亲本，平移、旋转、镜像等价只保留一个。每亲本产生 16 个扰动子代，按 PWE 排序，每亲本最多取两个子代继续优化。每材料每轮选 8 个密集复算。

| 来源 | 1/8.9 | 1/11.4 |
|---|---:|---:|
| 此前领先者 | 23.77% | 32.06% |
| 第一轮子代 | 23.75% | 31.72% |
| 第二轮子代 | 23.75% | 31.72% |

保留每种材料前三名进入独立复核。混合来源的结果不能直接归为生成模型的表现。优先检查冠军的数值稳定性、周期连通性和不同制造偏移下的共同带隙。

## 复核范围

两种材料分别排名。相对带隙 R = 2(U−L)/(U+L)，L、U 分别是第二带最大频率和第三带最小频率。全区离散网格与局部加密判断带边，有限采样无法证明连续全局最优。设置见[实验定义](../../../experiments/research/EXP-INV-098-宽带隙极限搜索.md)，结果与共享原始谱的对应关系见 `runs/20261214/EXP-INV-098_202612141632/results.json`。
