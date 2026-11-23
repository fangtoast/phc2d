---
title: EXP-DAT-152 B1与B9库存多频续补
summary: 复用未入库的开发侧粗频谱扩展B1和B9频率覆盖。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-147, EXP-DAT-148, EXP-DAT-151]
---

# EXP-DAT-152 B1与B9库存多频续补

EXP-DAT-147 的库存多频复核保留112个稳定带隙晶胞，B1、B9 开发侧唯一分配仍分别缺162和245个。本批继续复用开发侧已有81点十带频谱，对 B1 的0.28、0.30、0.32、0.34及 B9 的0.78、0.82、0.86、0.90、0.94、0.96依次各选最多16个晶胞。[已有复核](../../docs/results/data-provenance/EXP-DAT-147-B1B9跨带对库存复核.md) · [配置](../../configs/research/exp_dat_152_b1_b9_existing_coarse.yaml)

只选粗带隙大于0.005且粗带边包含目标的候选，按目标裕量降序和掩膜哈希确定性打破平局；排除现有混合集、并行批次的晶胞及并行批次母系，并跨组选不同母系。核验源池和频谱，再与现有开发、冻结评估及在途候选做周期对称近重复筛查；隔离后对剩余晶胞做密集全布里渊区和空间分辨率复核。保留每个候选身份与物理结果，报告稳定开隙及可靠覆盖，合并时再次核验划分。

频率点和每组上限是本次预选方案，不是最终配额。对象已被粗频谱筛选，结果不代表随机结构或生成器命中率。证据保存于 `runs/20261122/EXP-DAT-152_202611221240/`。

160个候选完成密集复核，B1保留55个、B9保留68个稳定正带隙。[复核结果](../../docs/results/data-provenance/EXP-DAT-152-B1B9库存多频复核.md)
