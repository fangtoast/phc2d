---
title: EXP-DAT-097 B5 候选跨带对补样
summary: 复用多频率 B5 候选已计算的其他粗带边，补充其他带对。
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
related_results: [EXP-DAT-094, EXP-DAT-095, EXP-DAT-097]
---

# EXP-DAT-097 B5 候选跨带对补样

EXP-DAT-095 的1024个候选均已计算九带对的81点带边；利用这些已有标签，优先补充当前数据较少的 B1、B6、B7、B8、B9 和 B4。[配置](../../configs/research/exp_dat_097_b5_source_other_bands.yaml) · [源批次粗筛](../../docs/results/data-provenance/EXP-DAT-095-B5多频率粗筛.md)

排除源批中 B5 粗开隙且已安排密集复核的候选。其余候选依次按 B1、B6、B7、B8、B9、B4 分配，每个晶胞至多分配一次、每个带对至多64个；候选需在相应带对粗开隙大于0.005，并优先覆盖配置的参考频率，其次按粗带隙宽度排序。排序是在观察源批粗标签后制定的定向补样规则，不作为选样方法的盲测对照。

保留源批次母体与后代的近重复筛查结果，并对选中候选与当前开发集、冻结评估母体及后代、在算候选执行额外筛重；隔离近重复结构后，在对应带对做密集全 BZ 与分辨率复核。保存全部候选、失败、带边和数值误差，不根据复核结果回填。

复核结果见 [EXP-DAT-097 结果](../../docs/results/data-provenance/EXP-DAT-097-跨带对补样复核.md)。
