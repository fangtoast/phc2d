---
title: EXP-DAT-030 稀缺频率母体变形
summary: 围绕28个已复核目标母体构造112个周期变形并做物理筛选。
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
related_results: [EXP-DAT-024]
---

# EXP-DAT-030 稀缺频率母体变形

围绕EXP-DAT-024中28个可靠覆盖各自目标的母体，各生成4个周期偏移或平滑周期位移变体，覆盖B2的0.40、0.42，B5的0.64、0.66及B6的0.67、0.70。先排除现有已复核开发集、主动学习验证集、已探索512候选池和正在复核的EXP-DAT-027及028候选的周期等价掩膜，并在各变体组之间去重。母体、变形参数、掩膜及排除集哈希均由清单保留。

六组共112个结构先做r64、9×9全BZ十带计算，按目标及母系统计粗筛命中；再对命中做密集复核。母体全部属于开发侧，变体不能作为独立盲测，亦不能把变体数量当成母系数。[配置](../../configs/research/exp_dat_030_sparse_verified_neighbors.yaml)
