---
title: EXP-DAT-017 B7近目标晶胞变形
summary: 围绕四个密采样带边接近0.57的B7晶胞生成周期变形并进行粗标。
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
related_results: [EXP-DAT-010]
---

# EXP-DAT-017 B7近目标晶胞变形

EXP-DAT-010的四个开发晶胞在数值门通过后仍未覆盖0.57，但正带隙位于目标附近。每个硬掩膜产生材料边界双向偏移各1个及随机相位周期位移6个，生成32个不同晶胞。保留母体、源样本、原物理复核哈希、偏移和位移参数，排除正方对称和周期平移等价项。

使用r64、9×9全BZ十带物理粗标，统计B7–B8 0.57及九个带对的完整频谱。粗标命中经与EXP-DAT-010一致的密网格及分辨率复核后纳入合格结构候选。配置见[exp_dat_017_b7_neighbors.yaml](../../configs/research/exp_dat_017_b7_neighbors.yaml)。
