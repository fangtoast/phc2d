---
title: EXP-DAT-046 独立场稀缺带对复核
summary: 102个独立场预选候选复核得到60个稳定正带隙。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-046
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 102个独立种子开发场的密集MPB复核
dataset_scope: B2、B3、B5、B6粗开隙预选候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-046_202611212340
---

# EXP-DAT-046 独立场稀缺带对复核

从独立场粗开隙中预选的102个不同晶胞均完成密集复核，60个保留稳定正带隙。表中目标频率覆盖经过带边数值不确定度收紧；各组按粗标签选样，不代表随机采样或生成器命中率。

| 带对 | 复核候选 | 稳定正带隙 | 可靠覆盖的开发目标频率 |
|---|---:|---:|---|
| B2–B3 | 20 | 16 | 0.40：0；0.42：2 |
| B3–B4 | 12 | 5 | 0.46：0；0.49：0 |
| B5–B6 | 40 | 19 | 0.64：1；0.66：0 |
| B6–B7 | 30 | 20 | 0.67：4；0.70：2 |

将本批与已复核开发数据合并并做周期等价去重后，930个晶胞可通过最大流为九对各分配80个不同晶胞。[开发侧配额分配](../../../runs/20261121/EXP-DAT-046_202611212340/development_v40_assignment.json) 这是数量检查：频率覆盖、B3目标母系上限和独立验证、测试配额仍未全部满足，也未达到每带对1,000个的正式目标。[逐组物理结果](../../../runs/20261121/EXP-DAT-046_202611212340/) · [数据目录](../../../data/catalog.yaml)
