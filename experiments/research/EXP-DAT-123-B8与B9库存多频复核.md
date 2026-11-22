---
title: EXP-DAT-123 B8与B9库存多频复核
summary: 复用历史粗带隙库存补充两个高阶带对的多频开发样本。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-116, EXP-DAT-120, EXP-DAT-121]
---

# EXP-DAT-123 B8与B9库存多频复核

独立场 PWE 引导在 B9 的两个目标上没有找到粗覆盖；历史库存中仍有多个频率的81点粗带隙候选。本实验从 B8 的0.76、0.80、0.84及 B9 的0.78、0.82、0.86分别选择16个此前未使用晶胞，先核查与开发、在算和冻结评估数据的重复，再做密集 MPB 复核。[配置](../../configs/research/exp_dat_123_b8_b9_stock_expansion.yaml) · [引导试点](../../docs/results/data-provenance/EXP-DAT-120-B8与B9多频粗筛.md)

使用已有粗标签选样，保证跨频率不重复，保留来源、筛重、完整频谱和复核失败；稳定开隙的开发侧结构可并入开发库。选择偏差使通过率不能解释为随机几何或生成器命中率；仍需独立评估与覆盖较少频率的后续探索。[密集复核结果](../../docs/results/data-provenance/EXP-DAT-123-B8与B9库存多频复核.md)

首次筛重参考包含了源库存，96个候选均因与自身精确匹配而被隔离。随后改用已使用开发结构、评估结构与冻结母体、已选库存和并行候选作为修正参考，重筛时96个均通过；再对历史冻结评估完整排除库补充筛查，也没有需要隔离的候选。各版本及参考来源均保留。[首次筛重](../../runs/20261122/EXP-DAT-123_202611220750/near_summary.json) · [修正参考](../../runs/20261122/EXP-DAT-123_202611220750/restricted_reference_v2_sources.json) · [重筛结果](../../runs/20261122/EXP-DAT-123_202611220750/restricted_near_summary.json) · [历史冻结池补充筛查](../../runs/20261122/EXP-DAT-123_202611220750/additional_near_summary.json)
