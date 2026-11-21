---
title: EXP-DAT-073 库存近重复筛查
summary: 历史库存的五个带对候选经过周期对齐近重复筛查。
page_type: evidence
status: draft
audience: 数据与生成式逆向研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-073
evidence_level: data_acceptance
evidence_date: 2026-11-21
evidence_scope: 320个候选对20515条参考和批内结构的1%像素近重复检查
dataset_scope: 历史正带隙库存开发候选
validation_backend: not_applicable
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-073_202611212230
---

# EXP-DAT-073 库存近重复筛查

320个旧标签候选经过1%像素周期对齐检查，初次筛选保留263个；57个隔离对象全部来自 B7 的两个频率组。相似匹配涉及已有参考和本批候选，因此旧标签中大量记录不能直接视为大量互异结构。[筛查明细](../../../runs/20261121/EXP-DAT-073_202611212230/near_summary.json)

对隔离对象进一步构造近匹配连通组，若整个连通组均未匹配已有参考，则固定保留一个代表，额外获得6个候选。再排除所有与参考或已选对象近匹配的结构，按近匹配关系作确定性贪心选择，又获得11个候选。两组各32个候选分别有14个和10个进入密集复核，其余八组各32个全部进入。[连通组分析](../../../runs/20261121/EXP-DAT-073_202611212230/near_components_analysis.json) · [逐对选择](../../../runs/20261121/EXP-DAT-073_202611212230/near_independent_analysis.json)

连通组按匹配关系传递连接，不等同于完整的形貌类别；贪心选择保证所选对象之间没有该阈值内的直接匹配，但不保证选出最多候选。稳定开隙及目标覆盖以密集 MPB 结果为准。

280个筛查后候选均已完成密集复核，204个保留稳定开隙，102个可靠覆盖各自指定频率：

| 带对 | 复核数 | 稳定开隙 | 可靠覆盖指定频率 |
|---|---:|---:|---:|
| B1–B2 | 64 | 44 | 17 |
| B4–B5 | 64 | 59 | 36 |
| B7–B8 | 24 | 5 | 1 |
| B8–B9 | 64 | 51 | 27 |
| B9–B10 | 64 | 45 | 21 |

B7 的0.57组14个中1个稳定开隙、没有可靠覆盖0.57；0.59组10个中4个稳定开隙、1个可靠覆盖0.59。首批6个连通组代表均没有保留正带隙。[0.57初选](../../../runs/20261121/EXP-DAT-073_202611212230/b7_0_570_refined_results.json) · [0.59逐对补选](../../../runs/20261121/EXP-DAT-073_202611212230/independent_b7_0_590_refined_results.json) · [0.57连通组代表](../../../runs/20261121/EXP-DAT-073_202611212230/representative_b7_0_570_refined_results.json)

候选经过旧标签预选和近重复筛查，上述比例描述该批库存的复核留存，不是随机结构或生成器的命中率。
