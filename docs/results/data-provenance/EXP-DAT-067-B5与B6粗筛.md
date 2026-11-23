---
title: EXP-DAT-067 B5 与 B6 粗筛
summary: 统计已锁定开发母体的四组稀缺频率粗覆盖。
page_type: evidence
status: draft
audience: 数据与生成式逆向研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-067
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 1024 个开发候选的81点全 BZ MPB
dataset_scope: 共享开发母体的 B5、B6 目标引导二值后代
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-067_202611212120
---

# EXP-DAT-067 B5 与 B6 粗筛

四组各256个候选完成81点 MPB，合计22个初步覆盖目标频率。当前随机场母体与 PWE 引导组合对这四个目标的粗命中较低，不能仅依靠扩大同类采样补齐数据。[分组统计](../../../runs/20261121/EXP-DAT-067_202611212120/coverage.json)

| 主带对 | 目标频率 | 粗开隙 | 粗覆盖目标 |
|---|---:|---:|---:|
| B5–B6 | 0.64 | 51 | 6 |
| B5–B6 | 0.66 | 42 | 5 |
| B6–B7 | 0.67 | 56 | 5 |
| B6–B7 | 0.70 | 73 | 6 |

后代与参考及批内对象的近重复检查中，71个与各自开发母体相近，没有发现其他匹配；母体和后代均保留同一谱系。[近重复筛查](../../../runs/20261121/EXP-DAT-067_202611212120/near_summary.json)

对22个粗覆盖候选进行密集 MPB 复核后，20个保持数值稳定的正带隙，其中15个可靠覆盖相应目标：四组依次为6/6、1/5、3/5、5/6（目标命中数/复核数）。全部20个正带隙结构已纳入开发集，来源母系保留。[B5 / 0.64](../../../runs/20261121/EXP-DAT-067_202611212120/b5_64_refined_results.json) · [B5 / 0.66](../../../runs/20261121/EXP-DAT-067_202611212120/b5_66_refined_results.json) · [B6 / 0.67](../../../runs/20261121/EXP-DAT-067_202611212120/b6_67_refined_results.json) · [B6 / 0.70](../../../runs/20261121/EXP-DAT-067_202611212120/b6_70_refined_results.json)

复核候选经过粗筛预选；上述比例不是随机晶胞或生成器的命中率，也不能据此认为其他几何不可行。
