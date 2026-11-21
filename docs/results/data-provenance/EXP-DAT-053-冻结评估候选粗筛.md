---
title: EXP-DAT-053 冻结评估候选粗筛
summary: 新冻结周期场评估池的非B3带对粗开隙候选已按固定规则选出。
page_type: evidence
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-053
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 1024个冻结晶胞的81点MPB粗筛及最大流分配
dataset_scope: 预先冻结的512个验证和512个测试随机周期场
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-053_202611211900
---

# EXP-DAT-053 冻结评估候选粗筛

验证、测试各512个独立随机场晶胞均完成81点全 BZ 十带 MPB。按求解前固定的每带对最多20个、每晶胞只分配一次的最大流规则，验证组从 B1–B2 至 B9–B10 分配 **20、20、1、20、20、20、20、20、20** 个，测试组分配 **20、20、0、20、20、20、20、20、20** 个；共321个候选进入密集物理复核。[粗筛结果](../../../runs/20261121/EXP-DAT-053_202611211900/results.json) · [固定复核分配](../../../runs/20261121/EXP-DAT-053_202611211900/refine_inputs/manifest.json)

全部候选与59,263条已知参考以及彼此按周期平移、D4 对称和40像素差阈值筛查，未发现近匹配。[几何筛查](../../../runs/20261121/EXP-DAT-053_202611211900/near_summary.json) 粗开隙数量不等于稳定正带隙或目标频率覆盖数量；B3 的不足由事先冻结的目标引导评估批次另行补充。测试组未用于模型训练或选择策略。
