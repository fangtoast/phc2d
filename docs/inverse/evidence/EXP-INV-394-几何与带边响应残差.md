---
title: EXP-INV-394 几何与带边响应残差
summary: 已知 208 次中几何残差回归未减误选。替换原样第三带峰值可纠正五次中的四次。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-394
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 几何与带边响应残差
dataset_scope: 388 全部 26 个完整起点，按起点留一
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-394_202612200859
---

# 几何与带边响应残差

| 62 点选择 | 第三带移动误差 | 第四带移动误差 | 误选 | 平均裕量损失 | 覆盖 |
|---|---:|---:|---:|---:|---:|
| 直接评分 | 67.85 | 18.36 | 5 | 36.79 | 185 |
| 谱残差 | 73.93 | 42.92 | 5 | 36.79 | 185 |
| 谱与几何残差 | 87.51 | 46.63 | 5 | 36.79 | 185 |

误差与损失单位为归一化频率的百万分之一。两项损失差的 97.5% 区间均为 [0, 0]。加入几何特征后平均移动误差增加。三法均把应选的增料判为交换，出现在请求 9、38、39 及 48 两档。原样 44 点判断调频方向只在 48 两档判反。

## 分开替换原样和频移

事后将每个修改的估计带边写成原样带边加估计移动量。只替换为全区真实移动量，五次仍全错。保留估计移动量、只替换原样第三带最高频率，剩一次误选，平均损失降至 2.66。替换原样两带结果相同，只替换第四带则仍错五次。三种修正均未增加覆盖。剩下的 48 单向首步 64 像素例，增料比交换名义裕量高 0.000554，两者均未覆盖目标。

原样峰值低估会改变哪侧带边限制裕量，即使两侧的相对移动都准确，也可能误判最优动作。上述替换需要事后全区信息。下一步从修改方案调出三个测点，直接验证同预算优先寻找原样第三带峰位是否有益。

[逐次选择](../../../runs/20261220/EXP-INV-394_202612200859/details.csv) · [分解](../../../runs/20261220/EXP-INV-394_202612200859/decomposition.csv) · [核验](../../../runs/20261220/EXP-INV-394_202612200859/decomposition.sha256)

[方案](../../../experiments/research/EXP-INV-394-几何与带边响应残差.md) · [统计](../../../runs/20261220/EXP-INV-394_202612200859/metrics.json)
