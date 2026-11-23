---
title: EXP-DAT-016 稀缺带对晶胞补采
summary: 面向B2、B5和B6以不同母体的周期偏移提出候选并复核。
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
related_results: []
---

# EXP-DAT-016 稀缺带对晶胞补采

对 B2–B3 的0.40、0.42，B5–B6 的0.64、0.66，B6–B7 的0.67、0.70，各从旧库中选16个不同的开隙母体。按已采样带边的目标裕量排序，排除EXP-DAT-013验证母体，每个母体最多选择一次。对硬掩膜施加1或2像素的周期材料扩张或收缩，排除已生成候选的周期等价形状。96个候选先按r64、9×9全BZ计算十条TE带，每条频谱同时更新九个带对的统计。实际硬像素粗标与源解析几何标签分开保存。

汇总每目标条件的粗标命中、不同母体数及计算成本。加密复核与最终训练、验证、测试谱系划分另行执行。配置见[exp_dat_016_sparse_pairs.yaml](../../configs/research/exp_dat_016_sparse_pairs.yaml)。

初筛获得的完整频谱还用于检查起始目标之外的带隙。除0.40、0.42、0.70原频率命中外，开发侧追加 B2–B3 / 0.44、B5–B6 / 0.68及0.70、B6–B7 / 0.74的粗标命中做密采样。追加晶胞及目标记录在运行目录各 `refine_*` manifest 中。初筛目标与追加开发频率分别报告。
