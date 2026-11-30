---
title: EXP-INV-026 扩充开发数据对照
summary: 加入 626 个开发晶胞后，四个条件、三个匹配种子的已确认命中数有增有减，粗阴性未全部加密。
page_type: evidence
status: draft
audience: 逆向设计与数据研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-026
planning_sync: completed
planning_ref: docs/inverse/planning/README.md
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 三种子四条件原始生成结果的81点MPB及粗命中密集复核
dataset_scope: v51均衡集与增加626个开发晶胞的几何导出
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-INV-026_202611231442
---

<!--
  Matched-seed conditional generation comparison using expanded development geometry.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-026 扩充开发数据对照

已核对[逆向规划中的对应事项](../../inverse/planning/README.md)。

增加626个开发晶胞后，四个条件、三个匹配训练种子的**已确认目标命中数有增有减，没有一致提升**。两组每条件各直接生成64个原始晶胞，均完成81点真实 MPB；所有粗命中和跨条件粗命中完成密集复核。粗阴性未全部密集复核，表中是已确认下界。[试点方案](../../../experiments/research/EXP-INV-026-扩充开发数据配对试点.md) · [基线结果](EXP-INV-025-连续频率生成粗筛.md)

| 条件 | 种子81 基线→扩充 | 种子82 基线→扩充 | 种子83 基线→扩充 |
|---|---:|---:|---:|
| B4–B5 / 0.57 | 0→0 | 4→1 | 0→1 |
| B4–B5 / 0.60 | 0→1 | 2→2 | 2→1 |
| B7–B8 / 0.57 | 2→2 | 2→3 | 3→2 |
| B7–B8 / 0.59 | 0→0 | 3→4 | 3→2 |

分母均为64，未按代理或几何筛选。两套模型的768个原始输出各自全部完成81点求解；扩充组84项结构与目标粗命中组合均已密集复核，全部16个源条件与目标条件交叉结果在每个种子均无求解缺失。[种子81](../../../runs/20261123/EXP-INV-026_202611231442/replay/seed_20262381/verified_matrix.json) · [种子82](../../../runs/20261123/EXP-INV-026_202611231442/replay/seed_20262382/verified_matrix.json) · [种子83](../../../runs/20261123/EXP-INV-026_202611231442/replay/seed_20262383/verified_matrix.json)

每个训练种子匹配生成随机种子和噪声编号；例如种子81的 B7 / 0.57 两组均确认2个，但确认命中来自不同噪声编号。未确认包括粗阴性及密集复核未确认者，不可视为均已严格证明失败。[逐噪声确认对照](../../../runs/20261123/EXP-INV-026_202611231442/confirmed_same_noise_comparison.json)

除开发晶胞由7,200增至7,826外，两组保持模型架构、训练步数、采样规则、频率留出区间和评估晶胞。新增样本并非均匀针对四个目标：B4无新增认证结构，B7 / 0.57及0.59分别增加5个和4个覆盖结构；因此该结果不否定更有针对性的补样。基线结果已知后提出此消融，属于探索性对照，现有评估集也不是最终隐藏测试。[新增数据支持](../../../runs/20261123/EXP-INV-025_202611232330/expanded_development_gain.json)

该结果表明直接增加这批开发数据尚未解决第一版生成器的低命中和频率控制问题。后续应针对目标频率的数据分布与条件建模进行对照，并继续按完整生成批次报告真实 MPB 确认比例；本试点不代表九带对连续调频或最大相对带宽任务已完成。

在两组生成结果的全部输入条件中，15个输出经密集复核可靠覆盖 B4–B5 / 0.57。与已有候选及评估库的1%周期对称近重复审计没有发现外部匹配；本批内部有两对近重复，保留 **13个开发候选**。原始物理谱和模型、种子、样本来源均已保留；其几何记录追加到现有9,626晶胞几何集后形成 **9,639晶胞**，开发7,839、验证900、测试900，评估晶胞保持不变。[筛查统计](../../../runs/20261123/EXP-DAT-198_202611231620/generator_hits_near/summary.json) · [扩充几何](../../../runs/20261123/EXP-DAT-198_202611231620/training_geometry_generator13_v51/manifest.json) · [物理批次](../../../data/generated/exp_dat_198_generator_b4_057_verified_v1/manifest.json)

这13个晶胞来自结果已观察的生成试验，只能用于开发；再次评估生成能力须使用新生成批次。它们尚未计入 EXP-DAT-195 的10,102晶胞候选库或9,000晶胞均衡实体。

扩充开发几何集中，可靠覆盖 B4 / 0.57 的晶胞由174增至187；覆盖0.60的由89增至90。其他频率的增量按各自认证带隙计算。[频率增量](../../../runs/20261123/EXP-DAT-198_202611231620/generator_hits_near/frequency_gain.json)

按同一训练种子和生成噪声比较切换输入频率：扩充组三个种子中，将 B4 输入切向0.57后，覆盖0.57的已确认数相对输入0.60分别变化0、0、−1；将输入切向0.60后，覆盖0.60的已确认数分别变化0、+1、+1，每组分母均为64。B7 两个目标的变化也有正、零和负值；现有样本未显示各种子一致的调频响应。这里比较的是已确认数，粗阴性未全部密集复核，差值不构成真实命中率差的界限。[交叉条件比较](../../../runs/20261123/EXP-INV-026_202611231442/frequency_switch_cross_matrix.json)

对上述相同噪声逐对比较二值晶胞，扩充组切换 B4 / 0.57与0.60 时，三个种子的平均变化像素比例分别为1.16%、2.05%、2.95%；切换 B7 / 0.57与0.59 时分别为1.90%、0.87%、1.09%，所有配对均有像素变化。这是未经周期平移或对称对齐的几何差异，不代表带隙移动或目标命中。[几何响应](../../../runs/20261123/EXP-INV-026_202611231442/frequency_switch_geometry.json)

进一步允许周期平移及正方晶格对称，对每组64对晶胞按最多40个像素的1%近重复门检查：扩充组 B4 的三个种子分别有35、8、4对通过，B7 分别有23、47、35对通过；没有完全周期等价的配对。这描述几何相似度，不能直接推断物理响应。[周期对齐诊断](../../../runs/20261123/EXP-INV-026_202611231442/frequency_switch_periodic_geometry.json)
