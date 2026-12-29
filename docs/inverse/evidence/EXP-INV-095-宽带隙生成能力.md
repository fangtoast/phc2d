---
title: EXP-INV-095 哪种生成条件更有效
summary: 1/8.9 下，输入 0.43 的生成组取得 18.11%，高于仅指定带对的 15.52%。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-14
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-095
evidence_level: solver_replay
evidence_date: 2026-12-14
evidence_scope: 三种子各 64 个，双材料共 1344 个条件实例，84 个密集名额。
dataset_scope: 正方晶格 TE B2–B3，64×64 二值晶胞，检索限于 v51 开发集
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261214/EXP-INV-095_202612141632
---

# EXP-INV-095 哪种生成条件更有效

**1/8.9 下，输入 0.43 的生成组取得 18.11%，高于仅指定带对的 15.52%。**

| 条件 | 1/8.9 | 1/11.4 |
|---|---:|---:|
| 仅带对 | 15.52% | 20.65% |
| 频率 0.43 | 18.11% | 未设此组 |
| 一步绝对宽度编辑 | 15.66% | 21.33% |
| 一步相对宽度编辑 | 15.66% | 21.35% |

以上取密集复核通过的最大值。频率模型与带对模型的训练经历不同，无法将差异全部归于条件。两类编辑共享同一批带对输出，在最终二值结构上各尝试一次最多 8 像素的梯度编辑。两组最优值相近，尚无证据说明相对宽度梯度更强。

1/8.9 的带对和频率组在原始 192 个输出中，粗网格分别显示 133、150 个正间隙。11 个生成相关分组的优胜者与 7200 个 v51 开发晶胞逐一比对，考虑平移、镜像、旋转后至少相差 263 像素。核查未覆盖全部微调数据。下一步以多步编辑对照扩大采样。

## 复核范围

两种材料分别排名。相对带隙 R = 2(U−L)/(U+L)，L、U 分别是第二带最大频率和第三带最小频率。全区离散网格与局部加密判断带边，有限采样无法证明连续全局最优。设置见[实验定义](../../../experiments/research/EXP-INV-095-宽带隙生成能力.md)，结果与共享原始谱的对应关系见 `runs/20261214/EXP-INV-095_202612141632/results.json`。
