---
title: EXP-INV-081 历史几何编辑对恢复
summary: 1,088 对历史几何全部回连，1,042 对具有两端收敛的同协议带边。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-12
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-081
evidence_level: solver_replay
evidence_date: 2026-12-12
evidence_scope: 既有密集 MPB 频谱与几何编辑逐对回连
dataset_scope: EXP-INV-027 主请求的开发母系
author: fangtoast
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261212/EXP-INV-081_202612121204
---

# EXP-INV-081 历史几何编辑对恢复

**1,088 对原样与周期变形中，1,042 对可用于分析带边变化，覆盖 1,016 个开发母系。** 全部几何已按原参数重建并与候选池逐像素核对。1,066 个不同原样对应 1,058 个母系，划分时应以母系为单位。[配对表](../../../runs/20261212/EXP-INV-081_202612121204/edit_pairs.csv)按母系分组，记录两端哈希、极值频率、误差、形变参数及带边变化。[求解协议](../../../configs/research/exp_inv_081_edit_recovery.yaml)沿用原密集计算设置。

| 范围 | 可分辨改善 | 可分辨恶化 | 差异未分辨 | 需补标 | 几何或母系缺失 |
|---|---:|---:|---:|---:|---:|
| 17 个主请求 | 258 | 595 | 189 | 46 | 0 |
| B8 / 0.76 | 18 | 19 | 11 | 16 | 0 |
| B8 / 0.80 | 13 | 29 | 9 | 13 | 0 |

两端都通过数值门时，裕量变化绝对值超过两端不确定度之和才判断方向。37 对至少一端未被原筛选流程选入该带对的密集计算，另有 9 对子体未收敛。[统计](../../../runs/20261212/EXP-INV-081_202612121204/results.json)保留所有分母。与[早期裕量清点](../../reports/PHC项目全景与研究讨论_20261204.md)相比，0.76 的 5 号和 0.80 的 31 号子体未收敛，各从恶化移入待补标。

原样来自开发库的高裕量检索，历史变形更常出现恶化。该分布不能估计在任意生成晶胞上选择编辑的收益。下一步在开发母系上匹配细桥和普通边界编辑的改动像素数及净面积，再冻结独立母系。[几何编辑方案](../../inverse/planning/从几何编辑到可控逆向设计.md)
