---
title: EXP-INV-096 哪些初值受益于局部编辑
summary: 扩散组入围的 24 对样本均有保守正收益，经典组有 2 对明确退步。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-14
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-096
evidence_level: solver_replay
evidence_date: 2026-12-14
evidence_scope: 对 097 四种优化方法的 96 个入围者复算其未编辑初值。
dataset_scope: 正方晶格 TE B2–B3，64×64 二值晶胞，检索限于 v51 开发集
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261214/EXP-INV-096_202612141632
---

# EXP-INV-096 哪些初值受益于局部编辑

**扩散组入围的 24 对样本均有保守正收益，经典组有 2 对明确退步。**

在优化前后都通过密集复核的配对中，扩散组两种材料的增量中位数分别为 1.93、2.42 个百分点，检索组为 0.28、1.48 个百分点。经典组只有 0.11、0.02 个百分点。随机组仅 3 对和 6 对满足双端开隙，不宜按其增量外推整批收益。

每步评估 1、2、4、8 像素提案，最多 20 步。扩散组 439 次有效迭代接受 394 次，24 对中有 9 对的至少一个带边位置移动超过 0.05 倒格单位，按周期与时间反演折算。极值点切换与简并都可能造成位置变化。

经典组 1/8.9 中有两个负例从 21.04% 降至 20.82%、22.75% 降至 22.59%，计入数值误差仍为负。筛选依据为优化后的得分，所以上述收益仅适用于入围者。下一轮应让初值和编辑后候选共同竞争。

## 复核范围

两种材料分别排名。相对带隙 R = 2(U−L)/(U+L)，L、U 分别是第二带最大频率和第三带最小频率。全区离散网格与局部加密判断带边，有限采样无法证明连续全局最优。设置见[实验定义](../../../experiments/research/EXP-INV-096-相对带宽局部优化.md)，结果与共享原始谱的对应关系见 `runs/20261214/EXP-INV-096_202612141632/results.json`。
