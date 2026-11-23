---
title: EXP-DAT-065 富余带对库存扩充
summary: 从既有频谱选取不同晶胞并密集复核以扩大开发集。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-027, EXP-DAT-033]
---

# EXP-DAT-065 富余带对库存扩充

从已有频谱中按 B1、B4、B8、B9 各两个目标频率选择开发候选，每个目标最多64个不同晶胞。排除已有复核、历史候选和预测器验证对象，并在提交 MPB 前对冻结评估参考及本批结构进行40像素周期对齐近重复筛查；保留和隔离命中的候选。[配置](../../configs/research/exp_dat_065_stock_expansion.yaml)

对通过筛查的硬掩膜逐结构完成密集全 BZ 和空间分辨率复核，记录旧标签到实际硬掩膜的留存及求解成本。库存按目标覆盖预选，结果用于开发集扩容，不能解释为随机结构或生成器命中率。每个晶胞的谱系只归开发侧，合并时重新进行周期等价去重。
