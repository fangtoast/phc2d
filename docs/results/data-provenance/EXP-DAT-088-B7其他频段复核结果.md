---
title: EXP-DAT-088 B7 其他频段复核结果
summary: 对256个 B7 其他频段粗开隙候选进行密集复核。
page_type: evidence
status: draft
audience: 数据与生成式逆向研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-088
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 256个 B7 开发候选的密集 MPB
dataset_scope: 已有81点 MPB 粗开隙预选候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-088_202611220130
---

# EXP-DAT-088 B7 其他频段复核结果

256个 B7–B8 粗开隙候选中，158个通过稳定正带隙复核；按预选条件，没有新增可靠覆盖0.57的结构。[逐晶胞复核](../../../runs/20261122/EXP-DAT-088_202611220130/refinement_results.json)

158个不同晶胞已合并至开发集，开发集共3738个不同晶胞，B7 认证数由280增至438；可靠覆盖0.57的仍为83个。重新合并后核验此前329条次级带对频谱及九带对各80个不同晶胞的分配。[真实数据检查](../../../runs/20261122/EXP-DAT-088_202611220130/overlay_validation.json)

这些候选与当前开发数据和在算批次按40像素周期对齐阈值筛查，未发现需隔离的近匹配；其来源批次也已对既有参考及批内候选筛查。[筛查](../../../runs/20261122/EXP-DAT-088_202611220130/near_summary.json)

候选经81点粗开隙预选，158/256不是随机结构或生成器命中率。记录母系不能等同于独立形貌族。
