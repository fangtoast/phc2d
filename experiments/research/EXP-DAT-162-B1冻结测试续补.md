---
title: EXP-DAT-162 B1冻结测试续补
summary: 为尚缺唯一分配数量的B1测试侧补充独立冻结候选。
page_type: plan
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-156, EXP-DAT-157, EXP-DAT-158, EXP-DAT-160, EXP-DAT-161]
---

# EXP-DAT-162 B1冻结测试续补

最新合并库在每带对100个测试晶胞的全局唯一分配中，B1–B2 仍缺20个。本实验预先冻结1024个独立测试母体，以0.27、0.29、0.31、0.33四个探索频率各生成256个后代。[当前配额](../../runs/20261122/EXP-DAT-156_202611221320/mixed_v34_validation.json) · [配置](../../configs/research/exp_dat_162_b1_frozen_test.yaml)

母体及后代均对现有开发、冻结评估和并行候选筛查周期对称近重复；冻结测试身份，在目标标签产生前确定。对通过者做81点十带 MPB，各频率按预定顺序至多选64个粗开隙候选做密集波矢和分辨率复核；统计稳定带隙与各目标可靠覆盖，合并前核验掩膜、母系和划分。后续开发候选也须排除本批全部冻结母体与后代。

预算和频率用于本批补样，不定义可行频域；固定物理引导与粗开隙预选不能代表随机或生成器筛选前命中率。证据保存于 `runs/20261122/EXP-DAT-162_202611221420/`。

1006个通过近重复筛查的候选完成粗算，135个粗开隙对象进入密集复核。[粗筛结果](../../docs/results/data-provenance/EXP-DAT-162-B1冻结测试粗筛.md)

135个粗开隙对象密集复核后，56个保留稳定开隙，完成与既有数据的掩膜和母系隔离检查。[复核结果](../../docs/results/data-provenance/EXP-DAT-162-B1冻结测试粗筛.md)
