---
title: EXP-DAT-116 B1 多频库存复核
summary: 复用历史 B1 粗开隙结构补充开发数据。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
superseded_by: null
related_results: [EXP-DAT-073, EXP-DAT-098, EXP-DAT-112, EXP-DAT-113]
---

# EXP-DAT-116 B1 多频库存复核

历史库存的81点 B1 带隙对0.28、0.30、0.32有较多覆盖，分别随机选择最多64个此前未选的不同晶胞。选择使用已存物理标签，频率是本批补样条件而非可行域边界。候选先排除已有开发结构、已选历史晶胞及现有预测器留出池，再与当前冻结评估母体和后代、并行开发候选及彼此做1%像素周期对齐近重复检查，保留筛查及排除记录。[配置](../../configs/research/exp_dat_116_b1_stock_expansion.yaml) · [既有库存复核](../../docs/results/data-provenance/EXP-DAT-073-库存近重复筛查.md)

通过筛查者执行密集波矢与分辨率 MPB，保留完整频谱、来源和失败；最终只接纳稳定开隙且开发划分可追溯的晶胞。因已有粗标签预选，复核通过率不能作为随机结构或生成器命中率。[复核结果](../../docs/results/data-provenance/EXP-DAT-116-B1多频库存复核.md)
