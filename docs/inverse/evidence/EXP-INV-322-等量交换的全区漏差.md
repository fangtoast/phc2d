---
title: EXP-INV-322 等量交换的全区漏差
summary: 两档收益主要来自共同命中的带宽差，补点削弱了 64 档的优势。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-322
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 等量交换的全区漏差
dataset_scope: 300 的名义完整配对，32 档 64 个请求、64 档 62 个请求
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-322_202612200247
---

# 等量交换的全区漏差

固定 [300](EXP-INV-300-等量两步全区验证.md) 的推荐与完整配对起点，分解 SS 减 UU 的覆盖相对带宽得分差。下表各项均为百分点。前两项变化依次为同四点换用 MPB 和继续补点；两列贡献以全部配对请求为分母。

| 每步像素 | 四点 FEM 优势 | 同点换求解变化 | MPB 补点变化 | 全区优势 | 共同命中贡献 | 单方命中贡献 |
|---|---:|---:|---:|---:|---:|---:|
| 32 | 0.5784 | −0.0014 | +0.0129 | 0.5900 | 0.5923 | −0.0023 |
| 64 | 1.0664 | −0.0096 | −0.0732 | 0.9836 | 0.9567 | 0.0269 |

两档各有 51 个请求共同命中。两档 SS、UU 因 MPB 补点丢失的命中分别为 3、4 和 4、2。任一侧带边内缩超过 0.0005 的次数分别为 10、10 和 9、10。64 档补点变化的描述性 95% 区间为 [−0.1682, −0.0038] 个百分点。该档排除一个未决起点，四点均值随配对范围改变。采样会影响单个设计能否交付，两档的主要收益仍来自共同命中时的带宽。

比较固定推荐无法判断全区重新选址的潜在收益。下一步用独立起点验证裕量与带宽的取舍。

[方案](../../../experiments/research/EXP-INV-322-等量交换的全区漏差.md) · [逐例](../../../runs/20261220/EXP-INV-322_202612200247/cases.csv) · [分解](../../../runs/20261220/EXP-INV-322_202612200247/metrics.json)
