---
title: EXP-INV-097 生成方法能否胜过经典几何
summary: 相同求解名额下，经典组在两套材料的三次重复中都领先。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-14
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-097
evidence_level: solver_replay
evidence_date: 2026-12-14
evidence_scope: 五组各 64 初值、8 粗筛、4 密集名额，三次重复，另设两档纯生成扩样。
dataset_scope: 正方晶格 TE B2–B3，64×64 二值晶胞，检索限于 v51 开发集
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261214/EXP-INV-097_202612141632
---

# EXP-INV-097 生成方法能否胜过经典几何

**相同求解名额下，经典组在两套材料的三次重复中都领先。**

| 方法 | 1/8.9 最佳 | 1/11.4 最佳 | 两套材料平均每次 GPU 秒 |
|---|---:|---:|---:|
| 经典几何加优化 | 23.60% | 32.06% | 31.3 |
| 随机加优化 | 13.96% | 17.88% | 74.8 |
| 检索加优化 | 20.20% | 26.73% | 46.4 |
| 纯扩散 | 17.03% | 23.43% | 13.8 |
| 扩散加优化 | 20.71% | 27.09% | 77.4 |
| 近似等时纯扩散 | 19.37% | 26.31% | 74.5 |

计时包括当次生成、PWE 排序与编辑，CPU 造形、历史训练、排队和物理验证单列。纯扩散另按实测批次时间取前 416–512 个初值。扩散加优化优于等时扩样的最佳值，三次重复不足以确立稳定优势。经典组在本次比较中同时取得更高最高值和更短的 GPU 用时。

与检索相比，扩散加优化的最高值稍高，但两套材料的三次中位数均较低。保持经典几何为主要对照，生成分支继续用于研究多样性与频率约束。

## 复核范围

两种材料分别排名。相对带隙 R = 2(U−L)/(U+L)，L、U 分别是第二带最大频率和第三带最小频率。全区离散网格与局部加密判断带边，有限采样无法证明连续全局最优。设置见[实验定义](../../../experiments/research/EXP-INV-097-宽带隙定额对照.md)，结果与共享原始谱的对应关系见 `runs/20261214/EXP-INV-097_202612141632/results.json`。
