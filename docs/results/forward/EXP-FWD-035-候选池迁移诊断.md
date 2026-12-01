---
title: EXP-FWD-035 候选池迁移诊断
summary: 将 K5 整谱模型和历史直接带边模型放到同一批已有 MPB 标签的 B4 开发晶胞上比较。
page_type: evidence
status: draft
audience: 正向模型与主动学习研究者
owner: fangtoast
last_reviewed: 2026-12-01
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-FWD-035
evidence_date: 2026-12-01
evidence_level: surrogate_held_out
evidence_status: pilot
evidence_scope: locked_external_ranking_on_existing_physical_labels
dataset_scope: EXP-DAT-199 的 256 个 B4–B5 / 0.57 历史开发候选
validation_backend: mixed
source_artifacts:
  - runs/20261201/EXP-FWD-035_202612012223/external_dat199
---

<!--
  Transfer of K5 full-spectrum checkpoints to a frozen external candidate pool.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-FWD-035 候选池迁移诊断

历史 K5 Global–Local 在 DAT-199 的 256 个开发晶胞中按目标裕量选择 64 个，找回了 **13 个粗网格命中中的 11 个，以及 5 个已确认密集命中中的 4 个**。同样使用 K5 训练标签的整谱 ConvNeXt 分别找回 12 和 5 个。Global–Local 的 B2–10 平均相对误差略低，ConvNeXt 的带边和目标裕量误差较低。这批结果支持把历史 Global–Local 用作候选排序参照。[Global–Local 逐晶胞预测](../../../runs/20261201/EXP-FWD-035_202612012223/external_dat199/strong_gl_seed0.csv) · [ConvNeXt 逐晶胞预测](../../../runs/20261201/EXP-FWD-035_202612012223/external_dat199/strong_cx_seed0.csv)

## 同池排序

两侧带边指 81 个波矢上的 B4 最高频率 $L$ 与 B5 最低频率 $U$。按 $m=\min(0.57-L,U-0.57)$ 降序选前 64，平分按原池位置排序。每行粗命中均可由全部 256 个 MPB 谱验证；密集列给出同一份 64 个名单中已有密核的数量和其中确认覆盖的数量。[冻结口径与名单范围](../../../runs/20261201/EXP-FWD-035_202612012223/external_dat199/freeze.json)

| 来源与选样策略 | B2–10 MRE | B4 上端 / B5 下端 MAE | 裕量 MAE | 81 点命中 / 64 | 已密核 / 64 | 已确认覆盖 / 64 |
|---|---:|---:|---:|---:|---:|---:|
| K5 Global–Local，seed 0，整谱推导 | 1.812% | 0.01157 / 0.01222 | 0.01087 | 11 | 25 | 4 |
| K5 ConvNeXt，seed 0，整谱推导 | 1.943% | 0.01080 / 0.01094 | 0.00963 | 12 | 27 | 5 |
| DAT-188 ConvNeXt，三成员直接带边，同一裕量排序 | — | 0.00941 / 0.01583 | 0.01203 | 9 | 19 | 3 |
| 同一 DAT-188 模型，历史混合选样规则 | — | — | — | 7 | 13 | 2 |
| 历史共享随机名单 | — | — | — | 1 | 4 | 0 |

两个强整谱模型使用相同的 K5 原训练划分（8,000 个晶胞），分别恢复自己的权重与输出标准化。DAT-188 模型来自不同训练池，以三成员的预测裕量均值排序；历史混合规则另外给模型分歧和随机探索留配额。原池有 13 个粗覆盖，随机选 64 个的粗覆盖数期望为 3.25。本次密集标签只覆盖 13 个粗覆盖和 16 个预先选定的近边界粗阴性，表中密集覆盖为下限；同池各组名单有重叠。[带边模型排序](../../../runs/20261201/EXP-FWD-035_202612012223/external_dat199/archived_cx_edge.json) · [历史选样与密核协议](../data-provenance/EXP-DAT-199-B4回灌前瞻对照.md)

## 等量补样能否迁移

在 EXP-FWD-035 的紧凑 Global–Local 上，定向补 64 个已标注样本，比随机补 64 个更能降低外池目标裕量误差，三个匹配种子均改善。各选 64 个候选时，两个种子保持相同的粗命中数和已确认密集命中数，第三个种子各增加一个。表内各项依次对应 seed 0、1、2；同一晶胞可被多组同时选中。[训练侧配对结果](EXP-FWD-035-等量补样对照.md) · [外池逐种子差值与名单](../../../runs/20261201/EXP-FWD-035_202612012223/external_dat199/results.json)

| 紧凑模型训练组 | B2–10 MRE（%） | 目标裕量 MAE | 81 点命中 / 64 | 已密核 / 64 | 已确认覆盖 / 64 |
|---|---|---|---|---|---|
| 原 256 个晶胞 | 12.28、11.90、11.42 | 0.0444、0.0464、0.0385 | 1、11、3 | 3、19、12 | 0、5、1 |
| 再加 64 个随机晶胞 | 11.96、11.35、10.60 | 0.0396、0.0460、0.0380 | 3、9、3 | 8、20、12 | 0、5、1 |
| 再加 64 个定向晶胞 | 10.13、9.68、9.14 | 0.0305、0.0303、0.0256 | 3、9、4 | 7、18、14 | 0、5、2 |

## 候选来源与物理合同

DAT-199 和 K5 均采用正方晶格、TE、$a=1$、$\epsilon_{\rm air}=1$、$\epsilon_{\rm mat}=8.9$、MPB 分辨率 64、mesh 3，同序的 $9\times9$ 全布里渊区波矢和十条频带。逐候选核对了求解输入掩膜与频谱哈希。K5 的输入是解析几何在 256 母栅格上计算的 64×64 面积分数；这里的 64×64 分片常数像素本身就是求解几何，每个像素的材料面积分数恰为 0 或 1。该步测量了从解析 Fourier 几何到像素候选的迁移。[波矢与求解器身份核验](../../../runs/20261201/EXP-FWD-035_202612012223/external_dat199/freeze.json)

256 个晶胞各自对应一个可从种子逐像素重建的独立周期场母体，和 DAT-198 不共用母体键。历史候选及训练参考清单覆盖 DAT-198 和 DAT-188。补充核验将候选与 K5 全部 8,000 个原训练晶胞的 64×64 面积分数比较，在整数像素周期平移及正方晶格旋转、镜像（D4）下，平均绝对差不超过 1% 的匹配数为零。本池内部同样未发现不超过 40 像素的近重复。所有 256 个晶胞均保留。[母体与训练行核查](../../../runs/20261201/EXP-FWD-035_202612012223/external_dat199/lineage_join.json)

外池、选样预算及评价口径在本轮模型打分前锁定。该池的历史物理结果此前已用于数据开发，本次没有新增 MPB 调用。实际新增求解成本和跨池稳定性需要独立前瞻样本。[实验规格](../../../experiments/research/EXP-FWD-035-等量补样对照.md) · [外池机器证据](../../../runs/20261201/EXP-FWD-035_202612012223/external_dat199)
