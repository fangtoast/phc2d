---
title: EXP-INV-647 换位子集全区复查
summary: 六例所选子集均优于全换位，五例超过原样。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-647
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 换位子集全区复查
dataset_scope: 646 六个退步案例，192 FEM 共同全区采样和局部加密。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-647_202612210359
---

# 换位子集全区复查

固定测点选出的最佳非空真子集在六组都优于全换位，五组还超过原样。正宽数由全换位的 2 恢复到原样的 3。没有新打开原先闭合的带隙。

| 起点尾号 | 子集位码 | 相对原样 | 相对全换位 |
|---|---:|---:|---:|
| 311359 | 38 | +359 | +1415 |
| 332145 | 22 | +167 | +221 |
| 345049 | 21 | +597 | +1342 |
| 350347 | 39 | +137 | +148 |
| 402834 | 42 | +146 | +308 |
| 441348 | 64 | −59 | +1372 |

差值为归一化频率百万分之一。位码从最低位起对应 633 的换位顺序。311359 保留第二、第三、第六对时，宽度从 0.000919 增至 0.001278，全部执行却降至 −0.000138。

441348 在补点后原样带宽从 −0.002169 下修至 −0.002539，说明 646 的共同峰位置仍受采样限制。其位码 64 低于原样，其他子集未经全区逐一验证。后续应从起点和低成本终点测量中选择位置，避免依赖事后已知的限制点。

[逐例](../../../runs/20261221/EXP-INV-647_202612210359/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-647_202612210359/verified.sha256)

[方案](../../../experiments/research/EXP-INV-647-换位子集全区复查.md) · [统计](../../../runs/20261221/EXP-INV-647_202612210359/metrics.json)
