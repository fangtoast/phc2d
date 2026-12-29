---
title: EXP-INV-246 预留编辑与覆盖全区验证
summary: 完整方法 24 步在 16 个母系中覆盖 15 个，保守覆盖 14 个，评分优于 8 步和同步数简化对照。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-246
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 预留编辑与覆盖全区验证
dataset_scope: 242 的 16 个预留母系、245 的 64 项推荐及 244 的两轮交换
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-246_202612192150
---

# 预留编辑与覆盖全区验证

复用 243 同掩膜结果，另算 85 个结构。覆盖目标才计相对带隙，未覆盖记零，未过数值门的推荐单列。以下为前缀内按四点选定后经全区 MPB 复核的结果。

| 策略 | 名义覆盖 | 保守覆盖 | 名义均分 | 保守均分 |
|---|---:|---:|---:|---:|
| 完整 8 步 | 11/16 | 11/16 | 0.07538 | 0.07538 |
| 完整 24 步 | 15/16 | 14/16 | 0.14243 | 0.13121 |
| 简化 8 步 | 8/16 | 8/16 | 0.03826 | 0.03826 |
| 简化 24 步 | 7/15 | 7/15 | 0.04897 | 0.04897 |

完整法 24 步相对 8 步的配对均差为 0.06705，同时区间 [0.04440, 0.09073]，保守为 0.05583 [0.03516, 0.07558]。与简化 24 步共同可判的 15 组上，均差为 0.09159 [0.05926, 0.11877]，保守为 0.07963 [0.04695, 0.11117]。简化法延长步数的均差为 0.00816 [−0.00196, 0.01863]，两版相同。检验针对评分，覆盖计数只作描述。

完整法恢复了 36 和 40，38 未覆盖，46 仅名义覆盖。简化 24 步的 32 未决。另两轮交换的 32 项推荐均可判，两种方法选择相同，平均有符号带宽 0.013044，四点 FEM 平均高估 0.001241，无法估计候选全集遗憾。下一步用 [271](../../../experiments/research/EXP-INV-271-多步带边竞争消融.md) 拆开带边重选、场差排序和等量交换。

[方案](../../../experiments/research/EXP-INV-246-预留编辑与覆盖全区验证.md) · [统计](../../../runs/20261219/EXP-INV-246_202612192150/metrics.json) · [逐例](../../../runs/20261219/EXP-INV-246_202612192150/cases.csv) · [交换](../../../runs/20261219/EXP-INV-246_202612192150/exchange_dense.csv) · [核验](../../../runs/20261219/EXP-INV-246_202612192150/check_design.log)
