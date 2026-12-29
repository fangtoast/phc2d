---
title: EXP-INV-936 随机编辑方向复查
summary: 随机几何编辑上 113 波完整梯度的变化量误差较小，方向准确率优势未通过检验。
page_type: evidence
status: draft
audience: 光子晶体逆向设计研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-28
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-936
evidence_level: solver_replay
evidence_date: 2026-12-28
evidence_scope: 复用 922 的 15×15 MPB，比较随机与定向编辑
dataset_scope: 48 个近失与 24 个闭隙起点，每个四种编辑
author: fangtoast
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261228/EXP-INV-936_202612280456
---

# 随机位移上能否复现高阶梯度的方向优势

**未通过方向检验。** 72 条随机编辑上，完整梯度由 29 波换为 113 波后，判对数从 45 增至 48，差 +4.17 个百分点，95% 区间 [−13.89, 22.22]。预测变化量的平均绝对误差从 0.000771 降至 0.000607，改善区间 [0.000059, 0.000289]。[设计](../../../experiments/research/EXP-INV-936-随机编辑方向复查.md) · [逐例结果](../../../runs/20261228/EXP-INV-936_202612280456/history.csv) · [分组误差](../../../runs/20261228/EXP-INV-936_202612280456/metrics.json)

## 同一起点，四种既有编辑

每个原结构只计算一次原点梯度，与四步编辑的最终净位移做内积，判断 15×15 MPB 目标裕量是否增加。随机位移受几何约束，起点由真实求解选取。按带对固定、带内查询和共享先验配对重抽 10,000 次。定向编辑本身使用 29 波规则。

|编辑策略|真实改善数|29 波完整梯度判对|113 波完整梯度判对|
|---|---:|---:|---:|
|随机|30|45|48|
|相位切向|54|54|55|
|剩余分量|59|59|58|
|完整梯度|61|61|61|

随机组恒猜恶化可判对 42 个。近失组由 30/48 提高至 32/48，闭隙组由 15/24 提高至 16/24。只用相位投影时从 42 降至 36，剩余投影从 38 升至 40。没有证据表明相位分量单独支配随机编辑。

[935](EXP-INV-935-求谱精度与编辑方向.md) 的方向收益受编辑选择影响。当前证据支持把 113 波用于生成后排序。尚不能据此增加生成中的求导开销。WSL Ubuntu meep_env 核对全部 288 个编辑掩膜和求解记录，未新增 MPB。[来源](../../../runs/20261228/EXP-INV-936_202612280456/run.meta.json)
