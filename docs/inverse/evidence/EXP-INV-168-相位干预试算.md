---
title: EXP-INV-168 相位干预试算
summary: 三组试算的带宽排序符合预测，单条带边的移动方向有反例。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-168
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: M9 加密 MPB，WSL 频谱复核，仅计时组
dataset_scope: 166 保留的三个计时组，母体及子体共 12 例
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-168_202612190532
---

# 相位干预试算

三个母体上的三种等面积编辑均按模型预期排出带宽顺序，九个子体全部通过采样与分辨率检查。正向编辑在三组中都比母体开隙更宽，负向编辑都更窄。表中数值为 B4 最小频率减 B3 最大频率，单位为归一化频率。

| 母体编号 | 正向 | 中性 | 负向 | 正负差预测 | 正负差实算 | 差值误差指示 |
|---|---:|---:|---:|---:|---:|---:|
| 124 | 0.037783 | 0.031119 | 0.025501 | 0.010696 | 0.012282 | 0.000568 |
| 214 | 0.021110 | 0.020196 | 0.012532 | 0.010391 | 0.008577 | 0.000558 |
| 537 | 0.045390 | 0.040549 | 0.024541 | 0.013261 | 0.020849 | 0.000637 |

三组中相邻两种编辑的带宽差也均超过相应误差指示。中性仅指模型中的相位贡献接近零。18 次单带边方向判断中，14 次正确、3 次相反、1 次未决。例如 124 正向编辑的下带边预测下降 0.000796，实算上升 0.001891，上带边升幅更大，因而带宽仍增加。考虑周期和波矢取反后，所选极值位置均未变。

[166 的配对](EXP-INV-166-相位干预配对.md)只匹配部分幅值和几何量，其他谐波仍可能联动。三组计时样本不计入[169 固定检验](../../../experiments/research/EXP-INV-169-相位干预固定检验.md)。先检验其余 32 组的平均方向，再以本征场和独立求解检查机制。

M9 分配 3.825 核时。WSL Ubuntu 的 meep_env 从回传频谱重算带边、误差与排序，未重复求解。[试算设计](../../../experiments/research/EXP-INV-168-相位干预试算.md) · [带边与极值](../../../runs/20261219/EXP-INV-168_202612190532/history.csv) · [组级结果](../../../runs/20261219/EXP-INV-168_202612190532/metrics.json) · [原始加密记录](../../../runs/20261219/EXP-INV-168_202612190532/results.json) · [核验](../../../runs/20261219/EXP-INV-168_202612190532/verification.log)
