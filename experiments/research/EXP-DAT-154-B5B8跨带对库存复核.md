---
title: EXP-DAT-154 B5与B8跨带对库存复核
summary: 复用已有开发侧粗频谱补充B5与B8多个频率区域。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-144, EXP-DAT-148, EXP-DAT-152, EXP-DAT-153]
---

# EXP-DAT-154 B5与B8跨带对库存复核

当前 B5–B6 和 B8–B9 开发侧唯一晶胞分配分别缺174和207个。复用已有81点十带开发频谱，按配置中的多个目标频率各选最多16个粗开隙候选，再做密集全布里渊区和空间分辨率复核。[当前配额](../../runs/20261122/EXP-DAT-148_202611221200/mixed_v29_validation.json) · [配置](../../configs/research/exp_dat_154_b5_b8_existing_coarse.yaml)

只选粗带隙大于0.005且粗带边包含目标的候选，按目标裕量降序和掩膜哈希确定性打破平局；排除现有混合集、并行批次的晶胞及并行批次母系，并跨组选不同母系。核验源池和频谱后，筛查现有开发、冻结评估和在途候选的周期对称近重复；隔离冲突后复核，保留逐晶胞来源和带边，合并时再次检查划分。

频率和每组上限是本批预选方案，不是最终配额；由于使用历史粗标签筛选，结果不代表随机结构或生成器命中率。证据保存于 `runs/20261122/EXP-DAT-154_202611221300/`。

182个候选完成密集复核，B5保留33个、B8保留112个稳定正带隙。[复核结果](../../docs/results/data-provenance/EXP-DAT-154-B5B8跨带对库存复核.md)
