---
title: 方法总览
summary: 从光子晶体的能带预测、主动选样和条件生成问题，找到方法原理、项目实现、配置与实验依据。
page_type: landing
status: draft
audience: 研究使用者、模型开发者与评审者
owner: 研究生维护，导师审阅研究主张
last_reviewed: 2026-12-01
reading_time: 6 minutes
primary_layer: L2
---

<!--
  Method entrypoint for phc2d.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 方法总览

给定晶胞，正向代理预测能带。给定一批未知能带的晶胞，主动学习决定下一轮花 MPB 预算标注哪些。给定设计目标，条件扩散生成新的晶胞。三个问题可以共享结构和频谱，评价时分别看留出集预测误差、每轮标注的收益和生成候选的物理命中率。

<a id="method-map"></a>

## 正向代理怎样复用到逆向任务

| 方法 | 晶胞如何变成能带预测 | 工程入口与已有比较 |
|---|---|---|
| FNO（Fourier Neural Operator） | 在傅里叶空间混合保留的空间模态，让远处的介电结构也能影响输出。`fno2d_band_v2` 将这一思想用于介电栅格到整张能带矩阵的回归。 | [频谱编码器](../../src/phc2d/models/band/fourier.py) · [A1 配置](../../configs/research/a1_forward_fair_v1.yaml) · [V2 留出集结果](../results/forward/a1_forward_query_fair_v1_20260726.md) · [FNO 原文](https://arxiv.org/abs/2010.08895) |
| ConvNeXt | 深度卷积先在各通道聚合局部几何，再混合通道。项目的 `convnext_band_v1` 用周期填充处理跨晶胞边缘的邻域，用回归头输出能带。主动选样也可复用这个骨干来预测上下带边。 | [周期卷积和输出头](../../src/phc2d/models/band/convnext.py) · [二值全胞配置](../../configs/research/full_cell_forward_upgrade_binary_50k_v1.yaml) · [两种材料表示的留出集结果](../results/forward/full_cell_forward_model_upgrade_50k_evaluation_20260810.md) · [ConvNeXt 原文](https://arxiv.org/abs/2201.03545) |
| Global–Local | `global_local_band_operator_v1` 在同一块中组合频谱分支与局部卷积分支，有独立注册名和权重。考察两支的作用时，把完整模型与同一数据域上训练的单支模型及容量对照比较。 | [分支组合](../../src/phc2d/models/band/factorized_operator.py) · [模型配置](../../configs/research/full_cell_global_local_bridge_exp_fwd_020_v1.yaml) · [十二域结果](../results/forward/EXP-FWD-023-七种训练制度十二域完整结果.md) · [单域容量对照](../results/forward/EXP-FWD-032-单域分支消融.md) |

将预测用于逆向筛选时，固定代理权重，先在留出晶胞上检查目标带对和带边，再对入选候选做 MPB 回放。整谱回归和目标筛选分别有自己的指标。[正向与查询代理](../forward/methods/正向与查询代理.md) · [代理选频与真实响应](../results/field-physics/代理选频与真实响应差异_20260825.md)

<a id="active-learning"></a>

## 主动学习怎样决定下一批 MPB 标签

起点是一批已有标签的晶胞和一个未标注候选池。每轮先用代理给未标注晶胞打分，冻结查询名单，再揭示或计算这些晶胞的频谱，把正例和负例都加入训练侧。用于比较的独立母系始终留出。只改变选样策略，才能在相同标注预算下看出各策略学到了什么。[选样与重训实现](../../src/phc2d/workflows/inverse/active_learning/edge_comparison.py) · [三策略配置](../../configs/research/exp_dat_034_b3_target_active.yaml)

| 想改善什么 | 怎样选样 | 怎样判断 |
|---|---|---|
| 提高对未知晶胞的预测精度 | 由多个预测器估计带边，按它们对目标裕量的分歧选样。文献中还有按贝叶斯末层预测方差选样的做法，可与现有集成比较。 | 比较等标签数下独立母系的带边误差，并检查不确定性与实际误差的关系。[Lopez 等原文](https://arxiv.org/abs/2601.16287) |
| 为某个频率找到更多合格晶胞 | 估计目标频率距上下带边的最小裕量，大者优先；也可给高分歧和随机探索预留配额。 | 在相同 MPB 预算下比较密集复核确认的命中数及独立母系数。[配额选样实例](../../src/phc2d/workflows/inverse/active_learning/ensemble_selection.py) · [主动搜索原文](https://proceedings.mlr.press/v70/jiang17d.html) |

B3–B4 的目标选样在两条已知母系上找到了更多可靠命中，留出的第三条母系上未能预测目标覆盖。B4–B5 的配对试点也没有观察到主动回灌优于同预算随机回灌的稳定优势。这两项观察解释了下一轮为何需要同时保留独立母系与随机对照。[B3 选样试点](../results/data-provenance/EXP-DAT-034-B3目标主动学习.md) · [B4 回灌试点](../results/data-provenance/EXP-DAT-199-B4回灌前瞻对照.md) · [数据规划](../data/planning/README.md)

<a id="diffusion"></a>

## DDPM、注意力和 DiT 在生成过程中各做什么

| 从哪个环节入手 | 在项目中怎样工作 | 源码、配置与出处 |
|---|---|---|
| DDPM（去噪扩散概率模型） | 训练时在已知晶胞上加噪，网络根据时间步和物理条件预测所加噪声。采样时迭代去噪得到候选。周期 U-Net 是栅格输入的一种去噪网络。 | [加噪、反向步进与损失](../../src/phc2d/inverse/generative/diffusion.py) · [周期 U-Net](../../src/phc2d/models/generative/diffusion_unet.py) · [栅格配置](../../configs/research/generative_inverse/exp_inv_024_unet_n56_v1.yaml) · [DDPM 原文](https://arxiv.org/abs/2006.11239) |
| Transformer 自注意力（attention） | 将图块或参数编码成 token。每个 token 依据 query 和 key 的相似度，对其他 token 的 value 加权求和，从而交换相距较远的结构信息。`DiffusionAttentionBlock` 用时间步和目标条件调制这一过程，晶格相对位置变体还加入周期位置偏置。 | [注意力块与相对位置](../../src/phc2d/models/generative/transformer.py) · [位置编码对照配置](../../configs/research/exp_inv_018_dit_layout_pilot.yaml) · [Transformer 原文](https://arxiv.org/abs/1706.03762) |
| DiT（Diffusion Transformer） | 用 Transformer 承担扩散过程中的去噪。图块 DiT 预测栅格上的噪声，参数化 DiT 按几何参数逐项预测噪声，后者还需把参数渲染成晶胞才能复核。选骨干时先确定交给 MPB 的几何表示。 | [两种 DiT](../../src/phc2d/models/generative/transformer.py) · [参数化配置](../../configs/research/generative_inverse/exp_inv_024_dit_n56_v1.yaml) · [DiT 原文](https://arxiv.org/abs/2212.09748) |

读生成结果时，分别追踪全部原始样本、排序入选集合以及 MPB 实际覆盖的目标。EXP-INV-018 在限定孔布局内得到通过独立复算的结构，同预算筛选下均匀提议也能命中。EXP-INV-024 的三个弱条件模型完成训练，但无引导和 PWE 引导的候选在该批次的 9×9 波矢采样下均未覆盖目标。[布局与图块比较](../results/inverse/EXP-INV-018-DiT与孔布局.md) · [训练、采样与 MPB](../results/inverse/EXP-INV-024-训练采样与MPB结果.md) · [生成式设计规划](../inverse/planning/生成式逆向/逆向设计研究方案.md)

## 深入阅读

| 主题 | 读完后应能回答 |
|---|---|
| [数据与表征](../概念/数据与表征.md) | V2 10k 和 full-cell 数据的结构、target 与 shape 有何不同 |
| [全胞双路线](../data/methods/全胞双路线.md) | 解析结构怎样进入 MPB、HDF5 和多分辨率栅格 |
| [正向与查询代理](../forward/methods/正向与查询代理.md) | Full-Wh、Query、DeepONet、FNO、ResMLP/CNN/ConvNeXt/TFNO 如何分工 |
| [本征场与 PINO](本征场与PINO.md) | 相位不变场损失、TE residual 和 Rayleigh 项如何计算 |
| [逆向设计与物理回放](逆向设计与物理回放.md) | 候选怎样生成、筛选、排序并接受 real-MPB 裁决 |

收录新论文时可查看[摘要、迁移设想和项目采用实例](../参考/参考文献.md#paper-intake)。按开发任务查找实现见[核心代码导航](../参考/核心代码导航.md)，核查模型注册与权重身份见[模型目录](../参考/模型目录.md)。
