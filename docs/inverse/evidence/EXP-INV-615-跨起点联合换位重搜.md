---
title: EXP-INV-615 跨起点联合换位重搜
summary: 74 个起点的 FEM 正宽数依次为 25、22、29。41 个换位不同的起点上，联合带宽均高于单峰。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-615
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 跨起点联合换位重搜
dataset_scope: 589 的五峰终点去除 269260，74 个已见起点，192 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-615_202612210112
---

# 跨起点联合换位重搜

在每个起点上比较原有五峰设计、单峰七步和联合七步。重搜后互补峰谷坐标，三者的平均有符号宽度分别为 −0.002577、−0.002502、−0.001780。联合相对起点的宽度差为 0.000797，配对 97.5% 区间 [0.000685, 0.000904]，正宽新增 5、丢失 1。相对单峰的宽度差为 0.000722，区间 [0.000511, 0.000946]，新增 7、丢失 0。本组通过预设 FEM 比较。三臂补点均未改变正负号。M9 分配 172.75 核时。

33 组终点相同。在其余 41 组中，联合均胜单峰，但只有 22 个联合终点为正宽，起点和单峰分别有 19、15 个。按归一化频率百万分之一计，联合比单峰的双点预测优势为 1433。多处修改叠加偏差多损失 204，第三带和第四带重搜损失分别少 31 和 43，实际优势约 1303。主要收益来自对多个位置的联合选址，叠加近似仍偏乐观。两种方案各有一个预测正宽而重搜后闭隙的样本。

已知样本的有限元诊断，不能直接解释为独立新母系的开隙成功率。616 用 MPB 检查同一批掩膜。

[逐例](../../../runs/20261221/EXP-INV-615_202612210112/contrast.csv) · [损失分解](../../../runs/20261221/EXP-INV-615_202612210112/decomposition.csv) · [核验](../../../runs/20261221/EXP-INV-615_202612210112/verified.sha256)

[方案](../../../experiments/research/EXP-INV-615-跨起点联合换位重搜.md) · [统计](../../../runs/20261221/EXP-INV-615_202612210112/metrics.json)
