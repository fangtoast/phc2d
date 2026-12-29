---
title: EXP-INV-552 五轮等面积编辑的全组合归因
summary: 五轮编辑的前两轮贡献约六成，59410 两分支均无单一主导开隙轮。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-552
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 五轮等面积编辑的全组合归因
dataset_scope: 550 跟踪组两起点各两分支，五轮交换的全部 128 个子集终点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-552_202612202058
---

# 五轮等面积编辑的全组合归因

59410 形状分支单独施加任一轮都未开隙，交互分支只有第一轮单独施加时出现正宽。从五轮终点撤去任意一轮，两分支仍保持 FEM 正宽。两分支分别有 17/32、23/32 个组合为正宽，没有一轮符合主导开隙判据。

| 起点与分支 | 前两轮占总收益 | 压低第三带峰贡献 | 抬高第四带谷贡献 | 总增益减去单轮增益之和 |
|---|---:|---:|---:|---:|
| 36833 形状 | 59.6% | 3255 | −414 | 1265 |
| 36833 完整 | 61.1% | 3354 | −578 | 1495 |
| 59410 形状 | 61.4% | 1265 | 1301 | 800 |
| 59410 交互 | 62.6% | 1615 | 538 | 1059 |

带边项和末列按归一化频率的百万分之一计。前两轮占比按五轮所有次序的平均边际贡献计算。前三轮在各自 16 个背景中均未出现负增益。第五轮在四分支分别出现 7、8、5、2 次负增益。59410 第五轮平均抬高第四带谷，但第三带峰也上移，抵消了部分收益。

WSL 核验原样与全集带边均复现 550，贡献闭合。联合增益包含极值重选和结构响应两种影响，仍需分离。553 检查两分支共享的局部加料位置。上述组合是事后重排，不能推断在线提前停止或跨起点优势。

[逐例](../../../runs/20261220/EXP-INV-552_202612202058/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-552_202612202058/verified.sha256)

[方案](../../../experiments/research/EXP-INV-552-五轮等面积编辑的全组合归因.md) · [统计](../../../runs/20261220/EXP-INV-552_202612202058/metrics.json)
