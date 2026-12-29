---
title: EXP-INV-099 领先结构经得起复核吗
summary: 预定排名中两种材料的最宽带隙为 23.77% 和 32.06%。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-14
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-099
evidence_level: solver_replay
evidence_date: 2026-12-14
evidence_scope: 各材料前三名 49 网格加局部采样，带边 256 复算，独立 FEM 与周期形态偏移。
dataset_scope: 正方晶格 TE B2–B3，64×64 二值晶胞，检索限于 v51 开发集
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261214/EXP-INV-099_202612141632
---

# EXP-INV-099 领先结构经得起复核吗

**预定排名中两种材料的最宽带隙为 23.77% 和 32.06%。**

| 高介电常数 | L | U | 数值敏感区间 | 周期连通秩 |
|---|---:|---:|---:|---:|
| 8.9 | 0.425715 | 0.540572 | 23.71%–23.83% | 2 |
| 11.4 | 0.406851 | 0.562169 | 32.01%–32.10% | 0 |

秩 2 表示沿两个独立方向连通，秩 0 表示无跨周期环路。WSL 以更高模式数重算六个晶胞的带边及邻域，最大频差为 3e-06。另用周期 Q1 有限元复核冠军极值点。两种材料前三名的扰动谱与能量分布均单列，腐蚀和膨胀按周期圆盘操作。

## 探索性发现

高介电区域腐蚀 1 像素后得到四个不同的更宽结构，已追加相同的加密检查、场分析和有限元复算。两套材料的最大值升至 23.94% 和 32.59%。前者不再覆盖 0.43。后者来自扫描环的细桥变体，数值区间为 32.5158%–32.6713%，覆盖文献换算值。MPB 512 与独立有限元 640 在原极值点分别给出 32.5485% 和 32.5410%。±1 像素的保守共同带隙降至 8.03%，±2 像素无共同开隙。原竞赛排名冻结，新增结构单列为事后发现。

[Men 等图 3](https://arxiv.org/pdf/0907.2267#page=12)的平方频率指标 31.68% 换算约为 32.52%。文献只在不可约区边界取值，无法据此确认同协议纪录。九带对扩展需要单独估算成本并冻结各自的对照。

## 复核范围

两种材料分别排名。相对带隙 R = 2(U−L)/(U+L)，L、U 分别是第二带最大频率和第三带最小频率。全区离散网格与局部加密判断带边，有限采样无法证明连续全局最优。设置见[实验定义](../../../experiments/research/EXP-INV-099-冠军结构物理复核.md)，结果与共享原始谱的对应关系见 `runs/20261214/EXP-INV-099_202612141632/results.json`。
