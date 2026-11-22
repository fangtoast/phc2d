---
title: EXP-DAT-145 B8全池前瞻选样对照
summary: 在全池MPB标签产生前冻结B8模型选样与随机对照，复用同一批物理查询。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-22
related_results: [EXP-DAT-127, EXP-DAT-133, EXP-DAT-144]
---

# EXP-DAT-145 B8全池前瞻选样对照

在 EXP-DAT-144 的独立候选池上，用同一冻结模型检验0.78和0.84条件选样是否比共用随机选样更有效；这是第三个独立池，频率条件和候选构成与此前对照不同，结果不预设方向。[配置](../../configs/research/exp_dat_145_b8_full_pool_prospective.yaml) · [此前对照](../../docs/results/data-provenance/EXP-DAT-133-B8第二池前瞻粗筛.md)

在本池任何 MPB 标签产生前，冻结两个目标组选样和随机组各64个，记录池、模型、预测、随机种子和选样哈希。EXP-DAT-144 按既定规则计算全部去重候选；本对照复用其粗算，且对全池粗开隙候选均复用密集复核，分别报告每组粗覆盖和可靠覆盖，保留选样重叠、查询成本和不利结果。若存在未密集复核的候选，明确披露该边界。

单池结果不证明普遍泛化，也不是生成器筛选前命中率。证据保存于 `runs/20261122/EXP-DAT-145_202611221130/`。

粗筛中0.78条件组命中3个、随机组2个，0.84条件组和随机组均为0；密集复核正在进行。[粗筛对照](../../docs/results/data-provenance/EXP-DAT-145-B8全池选样粗筛.md)
