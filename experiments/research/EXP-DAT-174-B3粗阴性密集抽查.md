---
title: EXP-DAT-174 B3粗阴性密集抽查
summary: 从前瞻查询并集的目标粗阴性中均匀抽取32个，检查密集复核漏判。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-167, EXP-DAT-171]
---

# EXP-DAT-174 B3粗阴性密集抽查

EXP-DAT-171 只对0.57或0.59粗覆盖者做密集复核，粗阴性可能包含密集复核后的可靠目标命中。本实验从其268个预冻结查询并集中，均匀随机抽取32个对两个目标均未粗覆盖的不同晶胞，使用同一密集波矢和分辨率协议复核。[前瞻粗筛](../../docs/results/data-provenance/EXP-DAT-171-B3回灌多种子前瞻粗筛.md) · [配置](../../configs/research/exp_dat_174_b3_coarse_negative_audit.yaml)

抽样种子和名单在本批密集结果产生前固定，核验来源掩膜及谱线；报告两个目标的可靠覆盖、稳定开隙、样本总数及其原选样组重叠。若发现粗阴性反转，将其作为额外已知命中分别计入对应组的补充结果，不改变原冻结名单或抹去不利结果。

该样本是预选查询并集中的随机抽样，不是整个512候选池的无偏样本；各策略在此抽样中的样本数可能很小。未抽查的粗阴性仍未知。证据保存在 `runs/20261123/EXP-DAT-174_202611230700/`。

32个抽样对象密集复核后1个稳定开隙，均不可靠覆盖0.57或0.59。[抽查结果](../../docs/results/data-provenance/EXP-DAT-174-B3粗阴性抽查.md)
