---
title: EXP-INV-206 全池四点机会与选址损失
summary: 四点复算中 11 组没有精准调频候选，另 2 组漏选。全部 9 个可覆盖母系均被选中。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-206
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 全池四点机会与选址损失
dataset_scope: 204 的 18 母系 5796 个候选，FEM 128 四点，配对 205 入选 MPB 结果
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-206_202612191642
---

# 全池四点机会与选址损失

**下一步优先扩大调频候选的有效范围。** 在冻结的 5796 个候选上，四点 FEM 复算发现 7 个母系有开隙且中心误差不超过 0.001 的方案，重选抓住 5 个。80 和 82 各有 4 和 9 个达标候选，均漏选。剩余 11 组最好的中心误差仍在 0.0124 至 0.0436 之间。另有 9 个母系能覆盖指定频率，重选均找到覆盖解。原样不计入候选。

| 四点指标 | 池内最优相对原样的平均改善 | 重选相对池内最优的平均损失 |
|---|---:|---:|
| 相对带隙 | 2.190 个百分点 | 0.110 个百分点 |
| 中心绝对误差 | 0.009064 | 0.000864 |
| 未覆盖计零的相对带隙 | 2.072 个百分点 | 0.030 个百分点 |

重选的调频达标和覆盖判别与 [205 全区 MPB](EXP-INV-205-场响应三任务加密验证.md) 一致。所有方法含原样分别有 4 和 1 条请求判别不同。未入选结构仅有四点复算，不能断言全区没有可行解。

15 次改选中，四点和全区得分的胜负一致。保持添加和移除数量的 6 次中重选 2 胜 4 负，改变增减量的 9 次中重选 8 胜 1 负。若只读母体原限制点，前者 0 胜，后者 3 胜。94 和 96 各出现三次，部分任务共用编辑。以上是同批诊断，无法把收益单独归因于位置或修改量。下一轮需把大小、位置与目标分开控制，复核 80、82，并保留开隙及覆盖约束。

M9 64 核 177 秒，子体四点合计约 2.26 进程小时。WSL Ubuntu meep_env 逐项重建 540 条计分并核对冻结选择。穷举只用于诊断。

[方案](../../../experiments/research/EXP-INV-206-全池四点机会与选址损失.md) · [候选机会](../../../runs/20261219/EXP-INV-206_202612191642/pool.csv) · [逐项损失](../../../runs/20261219/EXP-INV-206_202612191642/cases.csv) · [改选对照](../../../runs/20261219/EXP-INV-206_202612191642/cross.csv) · [核验](../../../runs/20261219/EXP-INV-206_202612191642/verification.log)
