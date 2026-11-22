---
title: EXP-DAT-126 B1库存多频续补
summary: 按四个频率复核未使用的B1历史库存晶胞。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-116, EXP-DAT-123]
---

# EXP-DAT-126 B1库存多频续补

四组共128个候选的密集复核已完成，64个保持开隙，已完成开发集合并审计。[复核结果](../../docs/results/data-provenance/EXP-DAT-126-B1库存多频复核.md) · [合并审计](../../runs/20261122/EXP-DAT-125_202611220810/overlay_validation.json)

B1–B2 开发侧按最终配额仍缺326个。历史库存中0.27、0.29、0.31、0.33有81点粗带隙候选，分别选择32个此前未使用晶胞，逐项排除已有开发、在算和冻结评估参考，密集 MPB复核后仅把稳定开隙的开发结构并入数据集。[配置](../../configs/research/exp_dat_126_b1_stock_expansion.yaml) · [前次库存复核](../../docs/results/data-provenance/EXP-DAT-116-B1多频库存复核.md)

保留来源、筛重、完整频谱、失败和各自目标覆盖。频率由库存观察确定，不表示可行域边界；此前粗标签预选使通过率不能解释为随机结构或生成器的命中率。预期证据保存在 `runs/20261122/EXP-DAT-126_202611220820/`。
