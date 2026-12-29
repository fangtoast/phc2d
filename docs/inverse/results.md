---
title: 逆向设计结果
summary: 按候选、批次和目标分别解释交付、调频与几何编辑结果，并可按实验编号核对记录。
page_type: landing
status: draft
audience: 光子晶体研究者与实验复现者
owner: 研究生维护，导师审阅科学判断
last_reviewed: 2026-12-12
reading_time: 5 minutes
primary_layer: L3
---

<!--
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 逆向设计结果

这些实验分别检验了能否找到一个合格晶胞、改变输入能否控制带隙位置，以及对已有晶胞做优化能否改善物理结果。读表时先确定比较的是原始候选、筛选后的结构，还是一次完整的设计请求。

| 结论与条件 | 比较或验收门 | 决定与证据 |
|---|---|---|
| v51 的 U-Net 在 B3–B4 两个目标上显示跨三种子频率响应；B7 新批次的 2/6 个区间下界为正 | 同噪声的匹配输入相对交叉频率输入在 B3 的逐种子保守区间下界均为正 | 保留未判定范围并对照检索和变形；WSL 已独立复核四例密集带边 [B7 新批次](../results/inverse/EXP-INV-028-B7频率控制复验.md) · [首轮证据](../results/inverse/EXP-INV-027-U-Net首轮诊断.md) |
| 九个带对各至少一个晶胞通过加密 MPB 复核 | 固定预算批次中 B7–B8 和 B9–B10 未通过，部分任务预算耗尽 | 继续验证固定预算命中率 [九带对结果与预算审计](../results/inverse/EXP-INV-022-单模型九带对验证.md) |
| 物理反馈降低带边误差，五个独立来源的优化终点未命中 | 三个目标频率下各路线均未取得覆盖目标的名义或三场景共同带隙 | 继续评估反馈方法 [证据](../results/inverse/EXP-INV-016-独立来源与物理反馈结果.md) |

## 九个带对都能开隙，为什么还有频率无法交付 { #delivery }

给定带对后，找到任何正带隙就可以满足开隙要求。指定频率之后，带隙还必须出现在合适的位置。能不能追加搜索也会改变问题。[EXP-INV-022](../results/inverse/EXP-INV-022-单模型九带对验证.md)允许多批搜索时累计找齐了九个带对的解。另行冻结的单批测试在预算耗尽时只完成部分任务，未运行的带对不能记为物理失败。

[EXP-INV-034](../results/inverse/EXP-INV-034-九带对交付测试.md)用固定预算测量交付。每个任务使用三个训练种子，每个种子输出 64 个候选，至少有一个确认解就算该批交付。下面三个分数使用了不同的统计单位。

| 统计单位 | 结果 | 可以据此判断什么 |
|---|---:|---|
| 只要求开隙的带对 | 9/9 | 九个带对均在三个种子中各有确认解 |
| 指定频率的任务 | 13/18 | 这些任务在三个种子中都交付了至少一个解 |
| 指定频率的批次 | 44/54 | 每个任务的三个种子分别计一次，部分任务只有个别批次交付 |

其中 B8–B9 / 0.80 的三个批次共 192 个候选，确认命中 0 个，确认未中 182 个，未判定 10 个。该轮没有可以交付的确认解。若要估计原始命中比例，仍要保留那 10 个未判定的可能影响。

## 看到更多确认解，怎样判断调频是否改善 { #frequency-control }

把同一噪声编号下的两份输出都按低频和高频评分。对于高频目标，问输入高频比输入低频能多得到多少个高频解。再把目标换成低频，反向比较。两个方向都达到预先规定的标准，才支持双向调频。

[EXP-INV-078](../results/inverse/EXP-INV-078-B8输入条件偏移配对试点.md)在一个已见的开发批次里保持 0.80 评分目标，把模型输入调到 0.805。确认命中从 9/64 增至 13/64，未判定分别为 13 和 12 个。配对后的 0.80 命中收益区间仍跨零，0.76 和 0.80 两个调频方向的保守区间下界也都为负。这次观察不足以判定固定偏移带来了可重复的调频收益。

## 对已有结构做修改，改善发生在哪里 { #edit-evidence }

[五个独立来源的优化](../results/inverse/EXP-INV-016-独立来源与物理反馈结果.md)显示，模型把带边估得更准，锁定的设计终点仍可能没有覆盖目标。判断修改是否有效，要把同一母体修改前后的物理带边放在一起看。

[EXP-INV-081](../results/inverse/EXP-INV-081-历史几何编辑对恢复.md)恢复了 1,088 对历史几何。1,042 对具备两端收敛的同协议带边，其中 258 对可分辨改善、595 对可分辨恶化、189 对差异未分辨，另有 46 对需要补标。原样来自开发库的高裕量检索。要评价事先选择修改的能力，还需要在未见母系上先选方案、后查看答案。[两次实际编辑](methods/生成与几何编辑.md#paired-edits)演示了如何读这样的配对。

[逆向规划](planning/README.md)记录待验证的问题，[证据入口](evidence/README.md)列出代表性求解记录。

<a id="inverse-evidence-index"></a>

## 按实验编号查结果 { #_2 }

同一编号可能有多份记录。以 `EXP-INV-022` 为例，先按问题找到对应的批次，再核对候选预算和复算条件。

| 要核对的结论 | 证据入口 |
|---|---|
| 同一检查点经多批采样后，九个带对各获得至少一个通过样本 | [多批累计结果](../results/inverse/EXP-INV-022-单模型九带对验证.md) |
| 单次固定预算批次的通过带对及停止原因 | [结果页的预算审计](../results/inverse/EXP-INV-022-单模型九带对验证.md) · [本地验收审计](../../runs/20261117/EXP-INV-022_multiband_202611172130/acceptance_audit.json) |
| 最早一轮冻结目标的通过情况 | [首轮采样](../results/inverse/EXP-INV-022-多带对首轮验证.md) |
| 加密采样如何改变单个开发晶胞的带边判定 | [带边校准](../results/inverse/EXP-INV-022-带边采样校准.md) |

<!-- evidence-index:start -->

<details markdown="1">
<summary>全部实验记录（927 条）</summary>

| 证据日期 | 实验与记录 | 结论 | 证据层级与状态 | 规划同步 |
|---|---|---|---|---|
| 2026-07-28 | [EXP-INV-004｜Objective-Bridge seed0 100/625 replay](../结果/EXP-INV-004-Objective-Bridge.md) | Test625 回放中，seed 0 的单模式和混合生成平均 MRE 分别为 2.2614% 和 2.3916%。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-11-05 | [EXP-INV-012 来源8梯度与物理复核](../results/inverse/EXP-INV-012-来源8梯度与物理复核.md) | 开发来源 8 在两个预设正梯度步长下的 MPB 目标裕量均高于初值，Adam 终点没有超过初值。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-11-05 | [EXP-INV-013 三来源纯代理对照](../results/inverse/EXP-INV-013-三来源纯代理对照.md) | 27 个锁定终点中，Adam 有 3 个在加密 MPB 中覆盖 0.57，均来自开发来源 8，DE 和随机各为 0 个。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-11-05 | [EXP-INV-014 物理反馈与残差校正对照](../results/inverse/EXP-INV-014-物理反馈对照.md) | 三个开发来源上，残差校正降低了新观测点的带边误差，各来源设计裕量的变化方向不一致。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-11-05 | [EXP-INV-015 制造鲁棒逆向对照](../results/inverse/EXP-INV-015-制造鲁棒对照.md) | 两条路线各 27 个锁定终点，均未在名义及 ±1/512 几何偏移下保留覆盖 0.57 的共同带隙。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-11-05 | [EXP-INV-016 独立来源与物理反馈结果](../results/inverse/EXP-INV-016-独立来源与物理反馈结果.md) | 五个独立来源上，纯代理和三种反馈路线的终点均未覆盖指定目标，残差校正降低了在线候选的带边误差。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-11-05 | [EXP-INV-016 独立来源纯代理结果](../results/inverse/EXP-INV-016-独立来源纯代理结果.md) | 五个独立来源的纯代理终点，同 k 全谱相对误差约 0.44%–0.80%，没有终点覆盖本批指定目标。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-11-18 | [EXP-INV-018 Bloch 引导的投影检验与物理残差排序](../results/inverse/EXP-INV-018-Bloch投影与残差排序.md) | 二值界面梯度排序在两个种子上分别得到 5/12 和 6/12 对同时覆盖两个目标窗口的候选。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-11-18 | [EXP-INV-018 DiT 和孔布局能否生成指定阻带](../results/inverse/EXP-INV-018-DiT与孔布局.md) | 在同一插值器筛选 16 个候选时，均匀提议与布局 DiT 的严格命中分别为 8/24 对和 7/24 对。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-11-17 | [EXP-INV-019 扩散生成与物理复核](../results/inverse/EXP-INV-019-扩散生成物理闭环.md) | B4–B5 目标 0.57 上，DDPM 和随机对照在 81 点 MPB 均为 0/20，每组加密的两个候选均未命中。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-11-17 | [EXP-INV-020 条件扩散与 MPB 验证](../results/inverse/EXP-INV-020-条件扩散与物理复核.md) | 最佳扩散候选在 r192 的有限 BZ 复核中覆盖 0.57，原 r64/96/128 分辨率门未通过。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-11-17 | [EXP-INV-022 带边采样校准](../results/inverse/EXP-INV-022-带边采样校准.md) | 一个 B3–B4 开发晶胞在 9×9 网格上覆盖 0.471，加密采样和局部细化后上带边降至 0.469357。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-11-18 | [EXP-INV-022 单模型九带对验证](../results/inverse/EXP-INV-022-单模型九带对验证.md) | 同一检查点经多批采样在九个指定带对各获得一个 MPB 通过样本，单次固定预算批次未达 9/9。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-11-18 | [EXP-INV-022 多带对首轮验证](../results/inverse/EXP-INV-022-多带对首轮验证.md) | 九个冻结目标中，首轮仅 B1–B2、B2–B3 和 B3–B4 各有生成晶胞通过 MPB 复核。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-11-20 | [EXP-INV-023 远程多带对续作](../results/inverse/EXP-INV-023-远程多带对续作.md) | 远程续作的 M9 密网格 MPB 复核覆盖 8/9 个带对，B7–B8 未通过。 | solver_replay / blocked | [completed](planning/README.md) |
| 2026-11-20 | [EXP-INV-024 训练、采样与 MPB 结果](../results/inverse/EXP-INV-024-训练采样与MPB结果.md) | 三个弱条件模型的 72 个无引导候选和 72 个 PWE 引导候选，在 9×9 MPB 上均未覆盖指定频率。 | solver_replay / blocked | [completed](planning/README.md) |
| 2026-11-23 | [EXP-INV-025 连续频率生成粗筛](../results/inverse/EXP-INV-025-连续频率生成粗筛.md) | 768 个原始输出完成 81 点 MPB，每个条件和种子的 64 个输出有 0–4 个密集复核确认命中，粗阴性未全部加密。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-11-23 | [EXP-INV-026 扩充开发数据对照](../results/inverse/EXP-INV-026-扩充开发数据对照.md) | 加入 626 个开发晶胞后，四个条件、三个匹配种子的已确认命中数有增有减，粗阴性未全部加密。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-02 | [EXP-INV-027 DiT 与 cVAE 诊断](../results/inverse/EXP-INV-027-DiT与cVAE诊断.md) | 三种子物理复核显示两种基线的匹配命中很少；图块边界与阈值连接现象值得单独检验。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-02 | [EXP-INV-027 U-Net 主请求扩域](../results/inverse/EXP-INV-027-U-Net主请求扩域.md) | 17 个主请求的检索和局部变形对照强于多数已判定 U-Net 候选，新增请求仍有较多未判定。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-02 | [EXP-INV-027 U-Net 首轮诊断](../results/inverse/EXP-INV-027-U-Net首轮诊断.md) | 三种子 U-Net 的配对补充复核显示 B3 频率条件收益可重复，其他带对仍有不确定性。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-02 | [EXP-INV-027 周期接缝读出消融](../results/inverse/EXP-INV-027-周期接缝消融.md) | 周期卷积读出未改善 DiT 图块边界统计，六请求物理比较尚不支持其收益。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-02 | [EXP-INV-027 跨带对条件诊断](../results/inverse/EXP-INV-027-跨带对条件诊断.md) | 对照 v51 母系覆盖、实际条件抽样和配对 MPB，确定 B4 条件分配实验。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-03 | [EXP-INV-027 B4 单请求三模型对照](../results/inverse/EXP-INV-027-B4单请求三模型对照.md) | 比较 B4–B5 / 0.54 下三个生成模型在固定 64 候选内的交付记录和失败类型。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-02 | [EXP-INV-028 B7 频率控制复验](../results/inverse/EXP-INV-028-B7频率控制复验.md) | 新噪声下 B7 双频配对收益部分跨零，未判定和样本量均影响判断。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-03 | [EXP-INV-029 B4 条件分配对照](../results/inverse/EXP-INV-029-B4条件分配对照.md) | 提高 B4 目标邻域条件比例未显示可靠物理收益，并观察到其他目标退化风险。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-03 | [EXP-INV-030 B4 母系控制对照](../results/inverse/EXP-INV-030-B4母系控制对照.md) | 同母系补样与 B4 损失加权均未显示可重复的命中或开隙收益；不能据此排除其他模型或数据路线。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-03 | [EXP-INV-031 B4 带隙重建诊断](../results/inverse/EXP-INV-031-B4带隙重建诊断.md) | 周期 U-Net 在低、中噪声下保住本批 B4 认证晶胞的开隙和目标覆盖，未触发跨母系复验。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-04 | [EXP-INV-032 B4 纯噪声采样与母系增量](../results/inverse/EXP-INV-032-B4纯噪声采样与母系增量.md) | 原采样与七母系短续训均在三个 64 候选批次交付 B4 确认解，后验均值采样三批均无确认解。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-04 | [EXP-INV-033 B4 母系数量与抽样份额](../results/inverse/EXP-INV-033-B4母系数量与抽样份额.md) | 固定每批 64 个纯噪声候选，比较 3 与 7 个独立母系及两档训练份额。四项配对比较均未显示 5 个百分点改善。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-04 | [EXP-INV-034 九带对固定预算交付](../results/inverse/EXP-INV-034-九带对交付测试.md) | 九个相邻 TE 带对的仅开隙任务均在三种子交付。18 个指定频率任务中有 13 个在三种子交付。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-04 | [EXP-INV-035 B8–B9 开隙与目标覆盖诊断](../results/inverse/EXP-INV-035-B8开隙重建诊断.md) | B8–B9 / 0.80 的低噪声双重复命中为 4/4 个母系。提高分辨率复核后，中噪声由 2/4 升至 3/4，达到预定门槛。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-08 | [EXP-INV-036 B8 纯噪声采样轨迹诊断](../results/inverse/EXP-INV-036-B8纯噪声采样轨迹.md) | B8–B9 / 0.80 的定向中段补算中，8 张粗筛开隙掩膜均确认未覆盖目标。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-08 | [EXP-INV-037 B8 同噪声权重对照](../results/inverse/EXP-INV-037-B8同噪声权重对照.md) | 旧权重在单种子同噪声对照中确认覆盖 1/64，在三种子独立复验中交付 2/3 批。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-08 | [EXP-INV-038 B8 局部边界成对扰动](../results/inverse/EXP-INV-038-B8局部边界成对扰动.md) | 两组正反扰动使 B9 下沿反向移动，最接近的 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-09 | [EXP-INV-039 B8 权重与噪声交叉对照](../results/inverse/EXP-INV-039-B8权重与噪声交叉对照.md) | 两批冻结噪声交换后，20262381 均未交付，20262382 分别交付 1 张和 2 张。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-09 | [EXP-INV-040 B8 带边代理引导](../results/inverse/EXP-INV-040-B8带边代理引导.md) | 小步代理引导在同噪声 64 张中未交付覆盖 0.80 的晶胞，#23 的 WSL 独立复核与 M9 一致。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-09 | [EXP-INV-041 B8 引导强度对照](../results/inverse/EXP-INV-041-B8引导强度对照.md) | 0.20 强度在同一开发噪声批仍为 0/64 确认覆盖，#23 的 WSL 与 M9 带边一致。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-09 | [EXP-INV-042 B8 最终引导强度对照](../results/inverse/EXP-INV-042-B8最终引导强度对照.md) | 0.80 强度在开发批为 0/64 确认覆盖，代表晶胞 WSL 与 M9 带边一致。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-09 | [EXP-INV-043 B8 未曝光母系变形](../results/inverse/EXP-INV-043-B8未曝光母系变形.md) | 四个母系的八张子代完成划分审计及 25×25 网格，预算停止时最终频谱均未完成。 | solver_replay / blocked | [completed](planning/README.md) |
| 2026-12-09 | [EXP-INV-044 B8 子代窗口外频段](../results/inverse/EXP-INV-044-B8子代窗口外频段.md) | 八张子代均确认开隙，四个母系各有两张可在封存窗外抽样。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-09 | [EXP-INV-045 B8 子代训练重放](../results/inverse/EXP-INV-045-B8子代训练重放.md) | 两组训练完成，历史控制检查点逐值重放未通过，转入同步控制物理对照。 | data_acceptance / completed | [completed](planning/README.md) |
| 2026-12-09 | [EXP-INV-046 B8 子代配对物理对照](../results/inverse/EXP-INV-046-B8子代配对物理对照.md) | 同环境两组各 64 张纯噪声输出均未确认覆盖 0.80，代表晶胞经 WSL 独立复核。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-09 | [EXP-INV-047 B8 子代曝光量对照](../results/inverse/EXP-INV-047-B8子代曝光量对照.md) | 固定噪声下高曝光 64 张未出现确认解，代表晶胞经 WSL 独立复核。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-09 | [EXP-INV-048 B8 高曝光带边引导](../results/inverse/EXP-INV-048-B8高曝光带边引导.md) | 高曝光检查点配合既有带边引导后，64 张仍无确认覆盖 0.80。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-09 | [EXP-INV-049 B8 可行母系几何距离](../results/inverse/EXP-INV-049-B8可行母系几何距离.md) | 成功与未命中晶胞对认证母系代表的最近距离重叠，不能仅凭接近程度解释交付差异。 | data_acceptance / pilot | [completed](planning/README.md) |
| 2026-12-09 | [EXP-INV-050 B8 平面波代理核验](../results/inverse/EXP-INV-050-B8平面波代理核验.md) | 两档有限截断的 B8 绝对带边误差较大；可分辨局部方向一致但证据有限。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-09 | [EXP-INV-051 B8 新增母系子代](../results/inverse/EXP-INV-051-B8新增母系子代.md) | 三个新增开发母系的五张子代获得窗口外可训练频段，代表晶胞经独立复核。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-09 | [EXP-INV-052 B8 母系多样性配对试点](../results/inverse/EXP-INV-052-B8母系多样性配对.md) | 固定子代曝光总量时，四母系和七母系单种子组均未交付确认覆盖。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-09 | [EXP-INV-053 B8 平面波方向交叉检查](../results/inverse/EXP-INV-053-B8平面波方向交叉检查.md) | 新配对中平面波近似存在单带边和带宽方向反例，绝对误差仍大。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-09 | [EXP-INV-054 B8 平面波截断收敛检查](../results/inverse/EXP-INV-054-B8平面波截断收敛.md) | 截断提高后误差下降，但所选八对的带宽方向仍有反例。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-09 | [EXP-INV-055 B8 高截断剩余配对检查](../results/inverse/EXP-INV-055-B8高截断剩余配对检查.md) | 高截断在剩余 56 对降低带边误差并提高方向一致数，但仍有反例。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-09 | [EXP-INV-056 B8 高截断开隙梯度扰动](../results/inverse/EXP-INV-056-B8高截断开隙梯度扰动.md) | 三对通过数值门的正反扰动与代理带宽方向一致，尚无确认覆盖。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-10 | [EXP-INV-057 B8 末步开隙引导配对试点](../results/inverse/EXP-INV-057-B8末步开隙引导配对.md) | 单种子同噪声配对中，末步引导交付 1/64 确认覆盖，控制组 0/64。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-10 | [EXP-INV-058 B8 末步引导三种子复验](../results/inverse/EXP-INV-058-B8末步引导三种子复验.md) | 三个独立训练种子的纯噪声批次均交付 0.80 确认覆盖。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-10 | [EXP-INV-059 B8 双频配对调节复验](../results/inverse/EXP-INV-059-B8双频配对调节复验.md) | 两个目标均能三种子交付，但双向命中收益的保守区间均跨零。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-10 | [EXP-INV-060 B2 与 B3 双向调频回退检验](../results/inverse/EXP-INV-060-B2与B3双向调频回退检验.md) | 既有宽度引导方法在两个带对的双向调频三种子回退门均通过。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-10 | [EXP-INV-061 B8 双频代理中心方向诊断](../results/inverse/EXP-INV-061-B8双频代理中心方向诊断.md) | 双频配对中高截断代理中心变化方向与可分辨 MPB 变化一致，绝对中心仍有偏差。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-10 | [EXP-INV-062 B8 中心梯度正反扰动](../results/inverse/EXP-INV-062-B8中心梯度正反扰动.md) | 五对可分辨扰动均同向，三个种子均有可分辨的目标裕量改善。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-10 | [EXP-INV-063 B8 中心引导纯噪声配对试点](../results/inverse/EXP-INV-063-B8中心引导纯噪声配对试点.md) | 单种子中心引导改善多数可分辨裕量，但双频收益区间仍跨零。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-10 | [EXP-INV-064 B8 近闭隙多步开隙诊断](../results/inverse/EXP-INV-064-B8近闭隙多步开隙诊断.md) | 八张近闭隙晶胞均可分辨增宽，七张确认开隙但无目标覆盖。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-10 | [EXP-INV-065 B8 多步开隙与中心引导试点](../results/inverse/EXP-INV-065-B8多步开隙与中心引导试点.md) | 多步引导增加确认开隙，但单种子双向命中收益区间均跨零。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-10 | [EXP-INV-066 B8 多步引导代理偏差诊断](../results/inverse/EXP-INV-066-B8多步引导代理偏差诊断.md) | 同网格代理中点偏高，冻结编号划分上的偏差修正明显降低验证误差。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-10 | [EXP-INV-067 B8 偏差修正配对试点](../results/inverse/EXP-INV-067-B8偏差修正配对试点.md) | 固定偏差修正产生确认解，但单种子双向调频收益区间均跨零。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-10 | [EXP-INV-068 B8 双网格开隙成对诊断](../results/inverse/EXP-INV-068-B8双网格开隙成对诊断.md) | 双网格引导均可增宽，加密网格未达到成对优势门槛。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-10 | [EXP-INV-069 B8 开隙后目标恢复诊断](../results/inverse/EXP-INV-069-B8开隙后目标恢复诊断.md) | 中心引导保住已有确认解，但可分辨裕量提升未达预设门。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-10 | [EXP-INV-070 B8 直接裕量成对诊断](../results/inverse/EXP-INV-070-B8直接裕量成对诊断.md) | 直接裕量引导达到局部配对门，纯噪声双向调频仍待验证。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-10 | [EXP-INV-071 B8 直接裕量新噪声双频试点](../results/inverse/EXP-INV-071-B8直接裕量新噪声双频试点.md) | 直接裕量方法在一个训练种子的新噪声批中通过交付与双向调频试点门，三种子验证进行中。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-11 | [EXP-INV-072 B8 直接裕量三种子双频复验](../results/inverse/EXP-INV-072-B8直接裕量三种子双频复验.md) | 三批均在 0.80 有确认解，但双向调频的三种子验收未通过。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-11 | [EXP-INV-073 B8 未收敛分辨率诊断](../results/inverse/EXP-INV-073-B8未收敛分辨率诊断.md) | 四个预选案例中三个通过更高分辨率数值门，原批次判定保持不变。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-11 | [EXP-INV-074 B8 未判定统一复核](../results/inverse/EXP-INV-074-B8未判定统一复核.md) | 统一复核后六个调频区间中三个下界为负，三种子联合门未通过。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-11 | [EXP-INV-075 B8 追加裕量引导成对诊断](../results/inverse/EXP-INV-075-B8追加裕量引导成对诊断.md) | 八对中三对物理裕量可分辨改善，局部扩展门未通过。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-11 | [EXP-INV-076 B8 停滞晶胞单像素诊断](../results/inverse/EXP-INV-076-B8停滞晶胞单像素诊断.md) | 三对中一对改善刚超过数值门，另两对裕量下降。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-11 | [EXP-INV-077 B8 独立种子候选搜索诊断](../results/inverse/EXP-INV-077-B8独立种子候选搜索诊断.md) | 八对均未达到可分辨改善门，两个原确认解保留。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-11 | [EXP-INV-078 B8 输入条件偏移配对试点](../results/inverse/EXP-INV-078-B8输入条件偏移配对试点.md) | 输入偏移后 0.80 有确认解，但双向调频门未通过。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-12 | [EXP-INV-079 B8 数值敏感性与失效诊断](../results/inverse/EXP-INV-079-B8数值敏感性与失效诊断.md) | 12 张统一补证后未定掩膜降至 4 张，六项调频检查通过五项。第三种子 0.76 下界仍为负。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-12 | [EXP-INV-080 B8 自适应八步引导](../results/inverse/EXP-INV-080-B8自适应八步引导.md) | 八对中三对可分辨改善，两个原命中只保留一个，停止扩展。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-12 | [EXP-INV-081 历史几何编辑对恢复](../results/inverse/EXP-INV-081-历史几何编辑对恢复.md) | 1,088 对历史几何全部回连，1,042 对具有两端收敛的同协议带边。 | solver_replay / completed | [completed](planning/README.md) |
| 2026-12-13 | [EXP-INV-082 带边换位](evidence/EXP-INV-082-带边换位.md) | 在 1,042 对开发样本中，把旧极值点扩大至近极值集合后，方向翻转仍有 16 对。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-13 | [EXP-INV-083 局部编辑可选收益](evidence/EXP-INV-083-局部编辑可选收益.md) | 64 个开发母体中，62 个三选一结果完整。事后最佳动作在双频分别修复 2 和 1 个确认未命中。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-13 | [EXP-INV-084 编辑响应首轮对照](evidence/EXP-INV-084-编辑响应首轮对照.md) | 三种子有序响应的平均带边误差最低，方向准确率仍低于始终预测恶化的 66.46%。 | surrogate_held_out / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-14 | [EXP-INV-085 双编辑开发对照](evidence/EXP-INV-085-双编辑开发对照.md) | 在 16 个开发验证母系上，双路差分的平均遗憾最低，正向差分与之接近。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-14 | [EXP-INV-086 独立母系编辑盲测](evidence/EXP-INV-086-独立母系编辑盲测.md) | 真实母谱下首轮反对称响应遗憾低于双路差分，重训后次序反转。两轮均修复两例，反对称响应换用代理母谱后均未修复。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-13 | [EXP-INV-088 生成解等价审计](evidence/EXP-INV-088-生成解等价审计.md) | 81 批原始生成中，71 批含确认解，增加两相几何筛查后剩 66 批。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-089 速度模型早期试算](evidence/EXP-INV-089-速度模型早期试算.md) | 三个训练种子的 U-Net 原始命中数排序不同，DDPM 通过几何筛查的命中数均较多，仅第二种子的筛后配对区间排除零。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-14 | [EXP-INV-090 周期重叠图块对照](evidence/EXP-INV-090-周期重叠图块对照.md) | 扩大周期窗口没有减少图块边界跳变，双相几何筛查通过数从 6 降至 0。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-14 | [EXP-INV-091 双域读出对照](evidence/EXP-INV-091-双域读出对照.md) | 可学习增益降低六个请求的图块边界跳变率，三组配对物理试算均无确认命中。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-092 生成结构编辑迁移](evidence/EXP-INV-092-生成结构编辑迁移.md) | 三个种子共 700 个确认未命中母体，只有 1 个出现确认修复，另有 22 个仍有未决编辑。三种冻结模型都错过唯一机会。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-093 三场景共同覆盖](evidence/EXP-INV-093-三场景共同覆盖.md) | 三个种子的 14 个 B8 名义命中都未能同时覆盖三个场景。放宽数值误差后，13 个结构仍无共同频率区间。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-14 | [EXP-INV-094 哪类几何能打开最宽的带隙](evidence/EXP-INV-094-经典几何双材料基准.md) | 四族初筛中，带桥的环在两种介电常数下均领先，达到 23.77% 和 31.74%。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-14 | [EXP-INV-095 哪种生成条件更有效](evidence/EXP-INV-095-宽带隙生成能力.md) | 1/8.9 下，输入 0.43 的生成组取得 18.11%，高于仅指定带对的 15.52%。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-14 | [EXP-INV-096 哪些初值受益于局部编辑](evidence/EXP-INV-096-相对带宽局部优化.md) | 扩散组入围的 24 对样本均有保守正收益，经典组有 2 对明确退步。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-14 | [EXP-INV-097 生成方法能否胜过经典几何](evidence/EXP-INV-097-宽带隙定额对照.md) | 相同求解名额下，经典组在两套材料的三次重复中都领先。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-14 | [EXP-INV-098 混合搜索能否推高上限](evidence/EXP-INV-098-宽带隙极限搜索.md) | 两轮搜索结束后，两种材料的入围首位经加密复算为 23.77%、32.06%。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-14 | [EXP-INV-099 领先结构经得起复核吗](evidence/EXP-INV-099-冠军结构物理复核.md) | 预定排名中两种材料的最宽带隙为 23.77% 和 32.06%。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-14 | [EXP-INV-101 从 64 到 256 设计网格的带隙提升](evidence/EXP-INV-101-细桥环与多带边联合优化.md) | 细桥环在 1/8.9、1/11.4 下达到 24.635% 与 33.188%，要求覆盖 0.43 时前者可达 24.461%。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-14 | [EXP-INV-102 稀疏母谱决策](evidence/EXP-INV-102-稀疏母谱决策.md) | 新 32 母系中 31 组可判定。84 点用完整母谱验证的 10.8% 核时，首轮反对称响应未降低遗憾，重训后降低。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-14 | [EXP-INV-103 稀疏谱形重建](evidence/EXP-INV-103-稀疏谱形重建.md) | 84 点学习重建把 B8 谱值误差降低约 55%，编辑收益集中在个别母系。普通插值保留了唯一的修复机会。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-14 | [EXP-INV-104 同母系编辑排序迁移](evidence/EXP-INV-104-同母系编辑排序迁移.md) | 排序损失让训练母系的双编辑排序正确数从 74/92 升至 92/92，在 102 的 48 个可区分请求中从 33 降至 27。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-14 | [EXP-INV-105 按母系分组检验排序监督](evidence/EXP-INV-105-按母系分组检验排序监督.md) | 在 46 个开发母系的折外预测中，区间监督改变 16 次选择，改善与恶化各 8 次，平均遗憾没有稳定下降。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-14 | [EXP-INV-106 混合监督换种子复核](evidence/EXP-INV-106-混合监督换种子复核.md) | 九个新种子下，混合监督的平均遗憾降低约 41%，两个母系贡献约 94% 的净改善。主区间跨零，保留和修复数不变。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-107 自主带隙搜索与频率约束](evidence/EXP-INV-107-自主带隙搜索.md) | 物理反馈搜索在六个自由带对和三个频率任务超过开发集对照。B4–B5 从 13.35% 升至 37.20%。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-15 | [EXP-INV-108 同预算差分对照](evidence/EXP-INV-108-同预算差分对照.md) | 三组种子中双路差分的平均遗憾均低于反对称响应。各模型都漏掉同一次修复，84 点母谱高估了原结构的带隙上边界。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-109 等点数带边采样](evidence/EXP-INV-109-等点数带边采样.md) | 三组 B8 回放中，84 点自适应采样与完整母谱给出相同选择。开发侧主差值区间触及零，去掉历史先验后带边估计不变。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-110 查询点数与批次](evidence/EXP-INV-110-查询点数与批次.md) | B8 存档上，带历史先验的 68 点方案复现所有可评价的完整母谱动作。52 点主比较未达遗憾改善标准。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-111 九带对文献复核](evidence/EXP-INV-111-九带对文献复核.md) | 固定九个晶胞换用 1/11.4，5 组相对带隙超过所核文献较高值，6 组绝对带宽高于 Kao。对称性和求解协议不同。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-15 | [EXP-INV-112 实测反馈选点成本](evidence/EXP-INV-112-实测反馈选点成本.md) | 本机四个 B8 母体实测，68 点比原 84 点少查 19%，墙时中位降幅只有 1.6%。52 点墙时下降 28.7%，尚需独立验证决策质量。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-113 按需追加母谱查询](evidence/EXP-INV-113-按需追加母谱查询.md) | 52 点后按分数差补点能复现 B8 完整母谱动作，但开发集丢掉一次修复。多数遗憾来自选错编辑。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-114 同点数子体测量](evidence/EXP-INV-114-同点数子体测量.md) | 保持 68 次查询，把 16 点转给两个子体，开发集双路差分平均遗憾从 176.41 降到 2.02。纯测量基线同样很强。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-115 跨几何测量计时](evidence/EXP-INV-115-跨几何测量计时.md) | 四个 B8 母体实测，后 16 点分给两种编辑的总墙时比中位数为 0.951。母系 13 的子体测量再次漏掉迁移后的极值。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-116 子体极值选点](evidence/EXP-INV-116-子体极值选点.md) | 固定 68 点，模型选点未降低开发集遗憾。简单分散布点纠正了 102 母系 13 的错选，母系 5 仍选错。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-117 子体测量跨带对回放](evidence/EXP-INV-117-子体测量跨带对回放.md) | 在 B8 选出的 32 个母系上，少量子体测量纠正了 B2、B3 的 35 次排序错误。两个带对都没有正带隙，无法评价修复能力。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-118 生成结构子体测量](evidence/EXP-INV-118-生成结构子体测量.md) | 在两组生成结构上，跨几何测量均降低平均遗憾，保住 12 个原命中并选中唯一可修复编辑。第二组通过几何筛查的命中少了一个。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-119 测量决策与几何筛查](evidence/EXP-INV-119-测量决策与几何筛查.md) | 只在原样可能命中时保护几何合格性，恢复了第二组少掉的一个合格命中。额外两个未决来自求解分辨率变化。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-120 未决编辑分辨率复核](evidence/EXP-INV-120-未决编辑分辨率复核.md) | 两个细桥编辑在高分辨率下仍偏离目标，原先测到的波矢已能排除这两次命中。原验证中的未决数保留。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-121 母子体测量反馈消融](evidence/EXP-INV-121-母子体测量反馈消融.md) | 根据当前母体的带边安排子体测点，两组生成面板的平均遗憾均下降。加入历史母谱后的额外改善区间都跨零。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-122 子体测量提前停止](evidence/EXP-INV-122-子体测量提前停止.md) | 两组共 512 次决策均复现完整八点选择。每个子体先测四点再按需追加，共少测 1968 点。两点后判断的节省更多，实际耗时取决于分批代价。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-123 分批停止实测成本](evidence/EXP-INV-123-分批停止实测成本.md) | 在十二个已知案例上，用 MPB 重测子体。提前排除时缩短了求解时间，测完八点时额外分批反而增加耗时。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-124 母子体全流程计时](evidence/EXP-INV-124-母子体全流程计时.md) | 先测两点再按需补六点，在 16 例中少测 90 点，选择全部不变。平均每例省 0.71 秒，区间跨零，未证实整个选择流程稳定加速。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-125 冻结对照跨设备复算](evidence/EXP-INV-125-冻结对照跨设备复算.md) | 双路差分在 CPU 上复现 512 个母体的集成选择，单模型分数超过原误差阈值，且一例单模型排序反转。保留原 GPU 复核要求。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-126 按带对生成母体的编辑测量](evidence/EXP-INV-126-按带对生成母体的编辑测量.md) | B2、B3 各 32 个请求中，36 个未命中母体的 72 个编辑在八点上均无正裕量。与双路差分的 16 次分歧中，15 次发生在两种编辑之间。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-127 物理优化轨迹策略学习](evidence/EXP-INV-127-物理优化轨迹策略学习.md) | 12 组开发试跑的粗 MPB 得分均胜随机且均低于物理场，历史反馈的收益尚未确认。 | solver_replay / pilot | [completed](planning/README.md) |
| 2026-12-15 | [EXP-INV-128 冻结编辑策略的显卡复核](evidence/EXP-INV-128-冻结编辑策略的显卡复核.md) | RTX 5090 重现 B8 的 18432 个存档分数，B2、B3 共 64 个请求的集成动作与 CPU 一致。插值结果相同，模型打分仍有跨设备偏差。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-129 固定预算的母子体分配](evidence/EXP-INV-129-固定预算的母子体分配.md) | 两组已揭盲 B8 回放中，省去母体追加八点、改给每个子体多测四点使平均遗憾上升。只更新原样分数偏向编辑，只更新子体位置偏向保留。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-130 第三种子冻结测量复核](evidence/EXP-INV-130-第三种子冻结测量复核.md) | 第三种子中，随母体选点相对固定位置降低了遗憾。历史母谱仅改变一次选择，未通过主比较。先四后四少测 1148 点，256 次决策均不变。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-131 编辑遗憾的数值敏感性](evidence/EXP-INV-131-编辑遗憾的数值敏感性.md) | 按当前母体布置子体测点的遗憾优势经数值扰动后仍在。52+8+8 与 44+12+12 的差异对扰动更敏感。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-132 按编辑方向选择首个测点](evidence/EXP-INV-132-按编辑方向选择首个测点.md) | 三组 B8 已揭盲回放中，按增减材料决定首个测点，第一点就排除了 780 个可排除子体中的 778 个。比先二后六少测 772 点，768 次选择均相同。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-133 按母体受限带边跳过编辑测量](evidence/EXP-INV-133-按母体受限带边跳过编辑测量.md) | 三组 B8 回放的 768 个请求中，377 个只测母体便可复现八点选择。余下请求一次测完比再分批多用 175 点，少用 371 轮子体测量。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-134 跳过编辑测量实测耗时](evidence/EXP-INV-134-跳过编辑测量实测耗时.md) | 在 24 个 B8 请求的本机配对计时中，按母体受限带边跳过子体测量，使平均总耗时从 30.00 秒降到 26.14 秒。全部选择和同批一次八点一致。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-135 跨带对预先判定跳过](evidence/EXP-INV-135-跨带对预先判定跳过.md) | 在获取子体观测前锁定的跳过规则复现了 B2、B3 全部 128 个八点选择。按此规则可跳过 52 个请求的子体测量。另有 4 个原本未中的母体出现八点正裕量编辑。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-136 编辑修复候选与跳过边界](evidence/EXP-INV-136-编辑修复候选与跳过边界.md) | 四个八点正裕量候选均经加密求解确认可修复，单选细桥也修复全部四例。八个定向选择的请求中，六个可分辨编辑次序，直接测量全部排对。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-137 单编辑与双编辑的取舍](evidence/EXP-INV-137-单编辑与双编辑的取舍.md) | B8 三组回放中，只测普通边界与两种编辑都测保住相同的 20 个命中并修复同一例。第二种编辑主要缩小了裕量损失。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-138 等测点覆盖两种编辑](evidence/EXP-INV-138-等测点覆盖两种编辑.md) | 逐例对齐测点后，两种编辑各测八点比普通边界测十六点的平均遗憾低，命中相同，第三组差异区间跨零。双路差分先挑一种编辑未改善总体名义遗憾。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-139 跨带对等测点选择](evidence/EXP-INV-139-跨带对等测点选择.md) | 105 个可测两种编辑的请求中，单选普通边界从八点加到十六点没有改选。两种各八点与普通边界十六点在 53 个请求上选择不同。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-140 等测点编辑实测耗时](evidence/EXP-INV-140-等测点编辑实测耗时.md) | 24 个可测两种编辑的 B8 请求中，两种各八点和普通边界十六点的子体阶段平均墙时分别为 8.834 秒和 8.791 秒，差值区间跨零。普通边界减到八点后平均用时 5.173 秒。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-141 插值编辑前后的频移](evidence/EXP-INV-141-插值编辑前后的频移.md) | 对编辑前后的频移做插值，在七组回放中比常数频移的谱值误差低 21.5% 至 30.3%。相对直接使用八点实测，960 个请求都没有改变动作。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-142 在母体测点之外查找带边](evidence/EXP-INV-142-在母体测点之外查找带边.md) | 每个子体仍测八点，把四点移到母体未测的位置后，三个 B8 生成面板的平均遗憾均未改善。第二组一个漏测的带边贡献了遗憾净增量的 94.1%。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-15 | [EXP-INV-143 同母体双向编辑](evidence/EXP-INV-143-同母体双向编辑.md) | 在 46 个开发母系的 92 个请求中，普通边界各增减一次比原同向两处编辑的平均稀疏裕量高 0.000816。改为按母体受限带边定向，92 次选择均与四种编辑全测一致。新编辑只在八点测量。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-16 | [EXP-INV-144 双向编辑候选加密复核](evidence/EXP-INV-144-双向编辑候选加密复核.md) | B8 开发母体 37 原样和两种增材均未中。普通边界减材后确认命中 0.76，薄区减材的八点正裕量在加密后转负。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-16 | [EXP-INV-145 受限带边定向迁移](evidence/EXP-INV-145-受限带边定向迁移.md) | 另 32 个 B8 母系上，普通边界双向编辑比原同向组合平均稀疏裕量高 0.000642。可配成双向编辑的 29 个母系中，按受限带边定向与全测 58 次选择相同。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-16 | [EXP-INV-146 选中编辑的偏移单点核查](evidence/EXP-INV-146-选中编辑的偏移单点核查.md) | 8 个经编辑的 B8 名义命中在至少一个偏移方向出现稳定越界信号，5 个两侧均有信号。尚未验收扰动后的全域带隙。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-16 | [EXP-INV-147 定向增材候选加密复核](evidence/EXP-INV-147-定向增材候选加密复核.md) | 第 9 号母体在目标 0.80 下，原样和两种减材均未中。细桥增材 32 个像素后加密裕量为 +0.002541，超过记录误差半径 0.000385。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-16 | [EXP-INV-148 双向编辑全组加密验证](evidence/EXP-INV-148-双向编辑全组加密验证.md) | 普通边界双向编辑降低了平均加密遗憾，确认命中仍为 3 次。按受限带边定向与全测的 64 次选择一致，唯一新增命中来自已知案例。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-16 | [EXP-INV-149 双频共享的编辑排除](evidence/EXP-INV-149-双频共享的编辑排除.md) | 在两组已揭盲母系上，按实测裕量上界逐轮补测，156 个请求均复现八点全测的选择和裕量。相比逐目标定向后共享，分别少用 8.45% 和 8.25% 的点。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-16 | [EXP-INV-150 双频共享实测耗时](evidence/EXP-INV-150-双频共享实测耗时.md) | 按实测裕量上界排除编辑，两个已揭盲面板的 156 次稀疏选择均与八点全测一致。计入母体后，两个面板的求解流程分别省时 4.16% 和 3.96%。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-16 | [EXP-INV-151 单目标编辑竞争测量](evidence/EXP-INV-151-单目标编辑竞争测量.md) | 七组已揭盲数据的 960 个请求均复现原八点决策。用已测编辑更新排除条件，较只与母体比较少用 2724 个点，多 6 轮子体测量。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-16 | [EXP-INV-152 编辑取舍与排序的损失](evidence/EXP-INV-152-编辑取舍与排序的损失.md) | 在四组 B8 回放中，按名义裕量计算，纠正两个编辑的次序比重新决定是否编辑能挽回更多损失。计入带边误差后，84 点主比较仅在 086 保持方向。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-16 | [EXP-INV-155 双频共享编辑位置搜索](evidence/EXP-INV-155-双频共享编辑位置搜索.md) | 在 46 个开发母系上，模型选址提高了平均稀疏裕量，但丢掉三次已知修复机会。若加密复核通过同点误差检查，模型最多修复两个请求，普通边界已确认四个。 | solver_replay / pilot | [completed](planning/从几何编辑到可控逆向设计.md) |
| 2026-12-18 | [EXP-INV-156 自由形态带边关系](evidence/EXP-INV-156-自由形态带边关系.md) | 对角傅里叶幅值有助于预测有符号宽度，但在 0.49 已开隙组增益很小。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-157 近重复与开隙](evidence/EXP-INV-157-近重复与开隙.md) | 对角谐波有助于判断是否开隙，在 0.49 已开隙组的带宽预测增益有限。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-158 开隙后的谐波筛选](evidence/EXP-INV-158-开隙后的谐波筛选.md) | 额外筛选一个谐波特征在四组中均提高平均误差。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-159 相位与贯通性](evidence/EXP-INV-159-相位与贯通性.md) | 相位与贯通秩联合模型在四组均改善带宽预测，0.49 的单独相位效应未过门槛。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-160 贯通秩差与相位迁移](evidence/EXP-INV-160-贯通秩差与相位迁移.md) | 贯通秩差消除秩不足，三项次要迁移对照通过，0.49 主比较区间跨零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-161 等样本来源对照](evidence/EXP-INV-161-等样本来源对照.md) | 等量混合训练在 0.49 组仅降低 1.83% 带宽误差，改善区间跨零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-162 稀缺区间补样](evidence/EXP-INV-162-稀缺区间补样.md) | 定向生成比自由生成补到更多窗口内样本，0.49 的带宽改善未通过主比较。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-163 等求解时间补样](evidence/EXP-INV-163-等求解时间补样.md) | 等最终求解进程时间回放中，定向生成在两个频率、三个种子均获得更多窗口样本。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-164 等标注时间补样](evidence/EXP-INV-164-等标注时间补样.md) | 等追加求解时间下，定向生成相对 v51 的带宽预测优势未获支持。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-165 共同范围等标注时间对照](evidence/EXP-INV-165-共同范围等标注时间对照.md) | 共同范围内等标注时间混合训练没有稳定降低带宽误差。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-166 相位干预配对](evidence/EXP-INV-166-相位干预配对.md) | 35/36 个母体找到符合预设匹配条件的三元组。 | data_acceptance / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-167 干预求解计时](evidence/EXP-INV-167-干预求解计时.md) | 六核内单线程多进程的吞吐最高，四种配置带边相关频率一致。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-168 相位干预试算](evidence/EXP-INV-168-相位干预试算.md) | 三组试算的带宽排序符合预测，单条带边的移动方向有反例。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-169 相位干预固定检验](evidence/EXP-INV-169-相位干预固定检验.md) | 加密 MPB 支持 31/32 组的正负编辑方向，母体 13 反向，正向编辑相对母体有 26 组明确改善。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-170 固定带边场响应](evidence/EXP-INV-170-固定带边场响应.md) | 两级有限元网格复现三个试算组在固定波矢的带宽排序，主要差别来自上带边。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-171 母体场方向预测](evidence/EXP-INV-171-母体场方向预测.md) | 母体场与相位公式在 31 组给出相同带宽方向，母体 13 预测相反。 | data_acceptance / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-172 固定波矢干预分解](evidence/EXP-INV-172-固定波矢干预分解.md) | 固定母体波矢时，有限元支持 31 组的相位预测方向，母体 13 出现反例。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-173 下带边竞争位置](evidence/EXP-INV-173-下带边竞争位置.md) | 三点有限元降低了八个换位样本的下带边位移误差，未换位组没有改善。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-174 新母系几何隔离](evidence/EXP-INV-174-新母系几何隔离.md) | v51 验证集的 100 个 B3 母系均通过与开发组的几何排重，已冻结候选顺序。 | data_acceptance / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-175 新母系设计冻结](evidence/EXP-INV-175-新母系设计冻结.md) | 32 个母系三项任务的五种方法共冻结 244 个不同推荐，待物理验证。 | data_acceptance / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-176 新母系加密计时](evidence/EXP-INV-176-新母系加密计时.md) | 两个计时母系的 15 个结构通过数值检查，正式组预估需 148 进程小时。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-177 新母系三任务验证](evidence/EXP-INV-177-新母系三任务验证.md) | 32 个新母系的六项主要比较区间均跨零，尚不能确认几何公式改善设计。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-178 保带隙变形回放](evidence/EXP-INV-178-保带隙变形回放.md) | 244 对中有一对非等价变形在保守检查下保持两带边。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-179 新母系推荐失误分解](evidence/EXP-INV-179-新母系推荐失误分解.md) | 母体校正降低预测误差，未提高三项设计的最优选择次数。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-180 带边信息与推荐](evidence/EXP-INV-180-带边信息与推荐.md) | 已测子体的四点带边与加密谱相同，补入 B3 信息改善了最大带隙选择。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-181 四点带边反例](evidence/EXP-INV-181-四点带边反例.md) | 1350 个可判样本中，四点未改变开隙判断，但有 3 例带边漏差超过 0.0005。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-182 偏离四点的带边](evidence/EXP-INV-182-偏离四点的带边.md) | 三个反例在实际带边位置的同点间隔缩小，单独加密方格仍有遗漏。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-183 偏移带边分辨率复核](evidence/EXP-INV-183-偏移带边分辨率复核.md) | 三档分辨率均复现带边偏移，774 的超容差幅度接近阈值。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-184 带边补点与留组核验](evidence/EXP-INV-184-带边补点与留组核验.md) | 直接间隔触发在开发组消除两次粗网格超差，留组无超差反例。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-185 局部间隔与中点竞争](evidence/EXP-INV-185-局部间隔与中点竞争.md) | 三个偏移点上，局部间隔收缩对带边的贡献超过了中点反向移动的影响。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-186 三任务决策与测点复审](evidence/EXP-INV-186-三任务决策与测点复审.md) | 四点回放在 96 项请求中改善 44 项，但 8 项仍不如原样，且存在带边偏移反例。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-187 偏移带边几何与场响应](evidence/EXP-INV-187-偏移带边几何与场响应.md) | 三个案例的边界较短、对角谐波差较大，周期连通性没有统一模式。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-188 等面积边界交换](evidence/EXP-INV-188-等面积边界交换.md) | 按两点场响应差选择交换位置，六组竞争值均可双向改变。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-189 交换后带边复核](evidence/EXP-INV-189-交换后带边复核.md) | MPB 复现六组场引导交换的竞争排序，仅 774 在两种交换间改变四点胜负。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-190 边界拆分与全区竞争](evidence/EXP-INV-190-边界拆分与全区竞争.md) | 全区有限网格支持 774 的 B4 最低点转向 M，另外两例仍在四点外。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-191 边界几何排序迁移](evidence/EXP-INV-191-边界几何排序迁移.md) | 邻域介质占比差未通过跨案例排序，两点场响应排序在三个案例上均较强。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-192 同形缺口位置对照](evidence/EXP-INV-192-同形缺口位置对照.md) | 三个案例在相同水平边界模板下均有正负响应，仅 774 的原偏移点与参考点发生胜负变化。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-193 缺口带边与模态追踪](evidence/EXP-INV-193-缺口带边与模态追踪.md) | 774 的单缺口使 M 反超偏移点，两点同序模式保持连续。776 出现四点内的竞争者更替。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-194 局部厚度与响应残差](evidence/EXP-INV-194-局部厚度与响应残差.md) | 加入局部厚度、对侧距离和绕行路径后，没有一组同时改善两个迁移案例。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-195 新母系缺口响应](evidence/EXP-INV-195-新母系缺口响应.md) | 16 组均选中四点最优缺口，12 组超过原样，尚无四点以外的压力案例。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-196 保留原样与缺口复核](evidence/EXP-INV-196-保留原样与缺口复核.md) | 四点场预测保留了四个不宜修改的母体，MPB 复算中十二组提高，四组保持。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-197 临界母系带边重选](evidence/EXP-INV-197-临界母系带边重选.md) | 24 个临界母系首选全部相同，重选未增加设计收益。774 压力编辑出现排序位置变化。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-198 临界开隙双网格复核](evidence/EXP-INV-198-临界开隙双网格复核.md) | 八个历史闭隙案例中四个在 192 档为正，575 一例从稳定闭隙转为稳定开隙。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-199 同向等面积位置验证](evidence/EXP-INV-199-同向等面积位置验证.md) | 固定增减方向和边界模板后，24 组首选均达到同池最高分，简单单带规则有 22 组选择相同。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-200 缺口开隙位置复核](evidence/EXP-INV-200-缺口开隙位置复核.md) | 575 上同形缺口在一个位置打开带隙，换到另一位置则加重重叠。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-201 带边重选压力测试](evidence/EXP-INV-201-带边重选压力测试.md) | 96 组中 5 组选择不同，有限元均支持重选。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-202 近等频带边竞争](evidence/EXP-INV-202-近等频带边竞争.md) | 32 个近等频母系有 7 次分歧，有限元在 6 次中支持重选。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-203 带边重选独立求解复核](evidence/EXP-INV-203-带边重选独立求解复核.md) | 两档 MPB 均支持两批平均改善。12 次分歧中 9 胜、2 负、1 次跨档变号。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-204 预留母系场响应设计](evidence/EXP-INV-204-预留母系场响应设计.md) | 18 个母系产生 5796 个候选，重选在 54 项请求中改变 15 次首选。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-205 场响应三任务加密验证](evidence/EXP-INV-205-场响应三任务加密验证.md) | 18 个母系均扩大带隙并降低中心误差。四点重选未稳定超过固定带边。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-206 全池四点机会与选址损失](evidence/EXP-INV-206-全池四点机会与选址损失.md) | 四点复算中 11 组没有精准调频候选，另 2 组漏选。全部 9 个可覆盖母系均被选中。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-207 分步调频与边界选址](evidence/EXP-INV-207-分步调频与边界选址.md) | 同样八次四点反馈下，两种固定顺序各达标 17 组，分步法 18 组。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-208 分步调频带边复核](evidence/EXP-INV-208-分步调频带边复核.md) | 双档 MPB 候选点复核中，分步调频达标 18 组，固定场顺序 15 组，随机顺序 14 组。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-209 选址与步长场反馈](evidence/EXP-INV-209-选址与步长场反馈.md) | 同量修改可改变调频幅度，冻结场与全更新四点均为 18 组达标。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-210 冻结场双档对照](evidence/EXP-INV-210-冻结场双档对照.md) | 全更新双档达标 18 组，冻结场 16 组，平均误差未改善。同点复算发现系统偏差。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-211 同点网格与校准](evidence/EXP-INV-211-同点网格与校准.md) | 65 个掩膜加密后均更接近 MPB，留母系校准进一步降低中心预测误差。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-212 留母系调频选步](evidence/EXP-INV-212-留母系调频选步.md) | 全更新留母系校准后，两档均有 15 组误差下降，双档达标仍为 18 组。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-213 外部母系几何隔离](evidence/EXP-INV-213-外部母系几何隔离.md) | 54 个几何筛查通过者均在 025 的扩充训练导出中，全部排除。 | data_acceptance / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-214 新随机场母系](evidence/EXP-INV-214-新随机场母系.md) | 4096 个新随机晶胞中仅 3 个四点正间隔，需续采。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-215 随机场母系扩展](evidence/EXP-INV-215-随机场母系扩展.md) | 65536 个随机晶胞有 48 个四点正间隔且通过几何隔离，按顺序取前 32 个。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-216 独立随机母系三任务推荐](evidence/EXP-INV-216-独立随机母系三任务推荐.md) | 32 组新随机母系冻结 1088 条推荐，530 个不同结构待全区复核。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-217 随机母系全区带隙验证](evidence/EXP-INV-217-随机母系全区带隙验证.md) | 32 个独立随机母系上，带边重选扩大相对带隙，调频校准降低误差，目标覆盖优势未确认。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-218 等面积增减介质与带边竞争](evidence/EXP-INV-218-等面积增减介质与带边竞争.md) | 四点 FEM 复算 2954 个编辑，移除与增加介质的下带边转移率为 20.2% 和 11.9%。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-219 四点外竞争与扩隙选错](evidence/EXP-INV-219-四点外竞争与扩隙选错.md) | 511 个可判结构中四点法误报开隙 19 次，两个上带边例外由中点下降抵消间隔增大。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-220 等面积交换分解](evidence/EXP-INV-220-等面积交换分解.md) | 母系 26 的交换使间隔贡献变负并保持偏移点优势，两处修改的贡献不能简单相加。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-221 桥口接触数对照](evidence/EXP-INV-221-桥口接触数对照.md) | 母系 26 断开桥口后仍保持交换带来的偏移优势，七种桥口的判断均由另一处移除改变。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-222 同预算分步覆盖](evidence/EXP-INV-222-同预算分步覆盖.md) | 32 个开发母系中两种策略四点覆盖各 17 组，直接优化的四点平均得分更高，等待全区复算。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-223 同预算覆盖全区验证](evidence/EXP-INV-223-同预算覆盖全区验证.md) | 直接优化与先调中心再扩隙覆盖相同的 17 组，直接法在共同可判母系上的平均覆盖得分高 0.00844。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-224 覆盖搜索动作消融](evidence/EXP-INV-224-覆盖搜索动作消融.md) | 八步覆盖搜索中，等量交换与场差排序分别提高四点得分，重选带边的平均优势未确认。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-225 动作消融全区验证](evidence/EXP-INV-225-动作消融全区验证.md) | 全区复核支持等面积交换与两带场差排序的贡献，预测时重选带边相对固定位置的优势未确立。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-226 覆盖搜索步数扩展](evidence/EXP-INV-226-覆盖搜索步数扩展.md) | 24 步直接优化的四点覆盖由 17 组增至 31 组，单带单向对照由 17 组增至 22 组，待全区复核。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-227 长轨迹覆盖全区验证](evidence/EXP-INV-227-长轨迹覆盖全区验证.md) | 完整策略延长至 24 步后，32 个开发母系中 30 个确认覆盖，1 个未覆盖，1 个未决。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-228 交换响应与极值重选](evidence/EXP-INV-228-交换响应与极值重选.md) | 250 次已选交换中，先叠加各点频移再重选带边，32 个母系的平均带宽误差均降低。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-229 预留母系几何隔离](evidence/EXP-INV-229-预留母系几何隔离.md) | 16 个预留母系均通过 2% 近重复检查，尚未评价设计结果。 | data_acceptance / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-230 未选交换组合验证](evidence/EXP-INV-230-未选交换组合验证.md) | 512 个随机组合的四点带宽误差降低约 52%，32 个母系中选址改善 6 个、退步 2 个。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-231 交换组合选址全区复核](evidence/EXP-INV-231-交换组合选址全区复核.md) | 全区复核中两法各开隙 31 组，八处分歧各胜四次，母系 16 的四点排序反转。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-232 交换距离与逐点残差](evidence/EXP-INV-232-交换距离与逐点残差.md) | 扣除单侧动作平均秩效应后，32 个母系中 25 个的最近距离与合成误差呈负相关。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-233 交换组合单次复算](evidence/EXP-INV-233-交换组合单次复算.md) | 复算前两名中两处改动更近的候选，纠正 3 组误选，比复算首名多纠正 1 组，优势未确立。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-234 新动作距离复算验证](evidence/EXP-INV-234-新动作距离复算验证.md) | 新动作中距离与误差仍呈负相关，按距离复算相对复算第一名 5 胜 4 负，未确认稳定优势。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-235 双候选带边复算](evidence/EXP-INV-235-双候选带边复算.md) | 四点预算分给前两名的预测带边后，64 组开发回放的误选从 8 组减至 3 组。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-236 交叉动作带边复算](evidence/EXP-INV-236-交叉动作带边复算.md) | 交叉组合下双候选复算的误选从 6 组降至 4 组，改善区间触零，余下四组最优编辑均排在第三或第四。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-237 交换组合几何隔离](evidence/EXP-INV-237-交换组合几何隔离.md) | 补查 2560 个交换组合后，16 个预留原胞对 25218 条参考几何及彼此均通过近重复检查。 | data_acceptance / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-238 母系23偏移带边回查](evidence/EXP-INV-238-母系23偏移带边回查.md) | 终点两个偏移位置在第 13 步首次推翻四点命中，原胞的第三带已经有四点外竞争。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-239 母系23八处改动分解](evidence/EXP-INV-239-母系23八处改动分解.md) | 第 13 步八处变化的 256 个子集中，四点命中 25 个，补查两个偏移位置后全部未覆盖。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-240 偏移带边引导修复](evidence/EXP-INV-240-偏移带边引导修复.md) | 母系 23 等预算四种搜索选出三个结构，六点引导的估计裕量为 0.001814，待全区复算。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-241 偏移修复全区验算](evidence/EXP-INV-241-偏移修复全区验算.md) | 已知两个偏移点用于生成和评分后，母系 23 恢复 0.49 的全区保守覆盖，仅用于评分未确认覆盖。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-242 独立随机母系三任务冻结](evidence/EXP-INV-242-独立随机母系三任务冻结.md) | 16 个预留母系的 544 条推荐对应 245 个结构，三项任务分别有 7、6、5 组因重选带边改变选择。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-243 独立三任务全区验证](evidence/EXP-INV-243-独立三任务全区验证.md) | 扩隙和调频优于原样，重选相对固定、校准相对未校准的优势均未通过同时校正。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-244 新母系八点选址](evidence/EXP-INV-244-新母系八点选址.md) | 16 个预留母系共 32 轮，前二各查四点和前四各查两点均选中四点最优。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-245 预留母系多步覆盖](evidence/EXP-INV-245-预留母系多步覆盖.md) | 预留组四点 FEM 估计完整策略 24 步覆盖 15/16，简化策略覆盖 13/16，待全区确认。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-246 预留编辑与覆盖全区验证](evidence/EXP-INV-246-预留编辑与覆盖全区验证.md) | 完整方法 24 步在 16 个母系中覆盖 15 个，保守覆盖 14 个，评分优于 8 步和同步数简化对照。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-247 同面积同邻域换位](evidence/EXP-INV-247-同面积同邻域换位.md) | 在 16 个第 18 步状态中，用场响应从八个匹配位置中选择，实算裕量均高于组内平均。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-248 竞争带边联合选址](evidence/EXP-INV-248-竞争带边联合选址.md) | 固定修改量后，联合选址在第 18 步改变七组位置，四点裕量均提高，命中数仍为 14/16。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-249 联合选址分歧全区复核](evidence/EXP-INV-249-联合选址分歧全区复核.md) | 第 18 步七处分歧中联合选址三次稳健胜出，第 22 步另有一次稳健退步。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-250 自动寻找偏移带边](evidence/EXP-INV-250-自动寻找偏移带边.md) | 三种 44 点方案均误判母系 23 的目标覆盖。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-251 带边移动追踪](evidence/EXP-INV-251-带边移动追踪.md) | 两种分轮方法均找回母系 23 的下带边，另有带边漏差超限。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-252 三任务终点带边追踪](evidence/EXP-INV-252-三任务终点带边追踪.md) | 四轮追踪的漏差超限数从均匀组的 78 降至 73，新增超限 13 个。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-253 自动选点引导修复](evidence/EXP-INV-253-自动选点引导修复.md) | 四组自动选点在母系 23 上选出四个不同结构，六点估计裕量均为正，待全区复核。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-254 独立终点带边追踪](evidence/EXP-INV-254-独立终点带边追踪.md) | 四轮优先追踪限制侧降低平均带边漏差，四种策略均有四次虚假覆盖。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-255 自动修复全区复核](evidence/EXP-INV-255-自动修复全区复核.md) | 母系 23 的两轮与四轮追踪都恢复 0.49 覆盖，均匀和单轮方案未通过。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-256 带边漏差与目标裕量](evidence/EXP-INV-256-带边漏差与目标裕量.md) | 四轮追踪新增的 13 个带边超限均发生在非限制侧，目标裕量误差均未超限。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-257 独立裕量误差复核](evidence/EXP-INV-257-独立裕量误差复核.md) | 四轮追踪降低两种加权下的裕量和带宽高估，但新增六个带边超限。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-258 轴向补点对照](evidence/EXP-INV-258-轴向补点对照.md) | 同为 44 点，轴向组减少上带边超限，对角线组减少下带边超限。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-259 独立轴向补点验证](evidence/EXP-INV-259-独立轴向补点验证.md) | 轴向补点将带边超限从均匀方案的 40 个降至 22 个，虚假覆盖从 4 个降至零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-260 双方向带边采样](evidence/EXP-INV-260-双方向带边采样.md) | 双方向组带边超限 53 个，保留轴向组的上带边收益，下带边比对角线多 1 个超限。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-261 独立双方向采样验证](evidence/EXP-INV-261-独立双方向采样验证.md) | 双方向平均裕量和带宽高估最低，超限数比单轴多四个。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-262 多步终点修复判定](evidence/EXP-INV-262-多步终点修复判定.md) | 62 个可判终点中有 15 个未覆盖。均匀采样漏掉 1 个，四种追踪方案都找全。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-263 预留母系带边竞争分解](evidence/EXP-INV-263-预留母系带边竞争分解.md) | 七组扩隙分歧都减少四点竞争损失，六组有符号带宽增加，面积混杂仍需排除。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-264 同增减面积扩隙对照](evidence/EXP-INV-264-同增减面积扩隙对照.md) | 两种等量条件下，重选带边在出现分歧的母系中均提高有符号带宽，超过保守误差界的分别有三组和两组。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-265 局部场与等面积带边预测](evidence/EXP-INV-265-局部场与等面积带边预测.md) | 局部场能识别更多四点内转移，但高估了竞争损失幅度。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-266 竞争损失幅度校准](evidence/EXP-INV-266-竞争损失幅度校准.md) | 分侧缩放降低预测误差，却使平均选中带宽下降。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-267 母系内带宽差学习](evidence/EXP-INV-267-母系内带宽差学习.md) | 同母系带宽差的预测误差下降，最优推荐仍未改善。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-268 原锚误差与竞争抵消](evidence/EXP-INV-268-原锚误差与竞争抵消.md) | 34 的两项高估部分抵消，40 的竞争损失真实存在，统一缩小竞争项会误导选址。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-269 实算带宽选址学习](evidence/EXP-INV-269-实算带宽选址学习.md) | 权重 1.15 在 16 个评价母系中仅改变 46 的选择，训练留一没有新增收益。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-270 分方向频移与带边重选](evidence/EXP-INV-270-分方向频移与带边重选.md) | 四系数降低频移误差和转移误报，未改善四点带宽选择。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-271 多步带边竞争消融](evidence/EXP-INV-271-多步带边竞争消融.md) | 固定带边排序的四点评分高于完整策略，移除交换和场差排序后分数下降，等待全区验证。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-272 多步消融全区验证](evidence/EXP-INV-272-多步消融全区验证.md) | 24 步允许交换稳定优于禁交换，重选带边未通过，场差排序仅名义通过。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-273 等量干预新母系](evidence/EXP-INV-273-等量干预新母系.md) | 65536 个随机晶胞中 66 个通过四点初筛与几何隔离，按顺序取前 32 个。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-274 独立同量选址冻结](evidence/EXP-INV-274-独立同量选址冻结.md) | 两个等量条件中分别有 12 和 8 个起点选址不一致，冻结 143 个不同掩膜。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-275 独立同量干预全区验证](evidence/EXP-INV-275-独立同量干预全区验证.md) | 两种等量条件下，重选比固定带边的有符号带宽均差均为正，通过预设检验。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-276 同量编辑轮廓核对](evidence/EXP-INV-276-同量编辑轮廓核对.md) | 固定和重选方法在两种条件共 20 对分歧中，只有 1 对是相同轮廓的平移。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-277 平移缺口选址冻结](evidence/EXP-INV-277-平移缺口选址冻结.md) | 32 个起点共 1556 个同形缺口位置，重选与随机有 32 处分歧，与固定法有 4 处。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-278 平移缺口全区验证](evidence/EXP-INV-278-平移缺口全区验证.md) | 同形缺口只换位置，母体场推荐在 32 个起点中有 30 个优于随机，23 个超过保守差值界。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-19 | [EXP-INV-279 缺口保留与单带冻结](evidence/EXP-INV-279-缺口保留与单带冻结.md) | 双带法 32 组全部采用编辑，单带法保留两组，两法有十组选择不同。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-280 缺口单带全区对照](evidence/EXP-INV-280-缺口单带全区对照.md) | 双带选址相对单带有小幅平均收益，允许保留未改变双带决策。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-281 同母系交叉频率](evidence/EXP-INV-281-同母系交叉频率.md) | 交换目标频率后，24 步四点诊断完整法覆盖 16 组、禁交换覆盖 15 组，待全区检验。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-282 交叉频率全区验证](evidence/EXP-INV-282-交叉频率全区验证.md) | 14 个完整母系中，交换的覆盖评分收益在 0.44 高于 0.49，名义与保守均差区间均为正。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-283 同量竞争损失分解](evidence/EXP-INV-283-同量竞争损失分解.md) | 固定法限定面积时八次胜出均逆转原带边排序，母系 4 另有四点外反转。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-284 同量选址补点回放](evidence/EXP-INV-284-同量选址补点回放.md) | 双方向 44 点减少虚假开隙，七种测量方案均未纠正 4 号选址。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-285 双带边等预算追踪](evidence/EXP-INV-285-双带边等预算追踪.md) | 在同一 44 点预算下，两侧均分加密未纠正母系 4，另在 27 发生界内反转。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-286 缺口选址排序预警](evidence/EXP-INV-286-缺口选址排序预警.md) | 两种预警均错过唯一一次排序翻转。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-287 预留双频交换搜索](evidence/EXP-INV-287-预留双频交换搜索.md) | 四点推荐中完整策略覆盖 62 次，禁交换覆盖 55 次，待全区复核。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-288 预留双频全区复核](evidence/EXP-INV-288-预留双频全区复核.md) | 27 个完整起点复现了交换在 0.44 比 0.49 收益较大的现象，另有 5 个起点未决。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-289 双频收益拆分](evidence/EXP-INV-289-双频收益拆分.md) | 全区完整配对中，固定目标的收益差主要来自搜索选出的结构变化。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-290 等距双向目标](evidence/EXP-INV-290-等距双向目标.md) | 初始四点等距时两侧均从交换中获益，低侧优势未获支持。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-291 轨迹与推荐拆分](evidence/EXP-INV-291-轨迹与推荐拆分.md) | 固定双频下的四点交换收益差主要来自轨迹，等距时三项区间均跨零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-292 等距目标全区复核](evidence/EXP-INV-292-等距目标全区复核.md) | 32 个起点上等距两侧的交换收益差区间跨零，未证实低侧更有利。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-293 首次交换与路径收益](evidence/EXP-INV-293-首次交换与路径收益.md) | 首次交换相对单向修改平均拓宽四点带隙，同时增加目标与带边中点的距离。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-294 仅首次交换对照](evidence/EXP-INV-294-仅首次交换对照.md) | 两批四点评分均支持允许后续交换，首次交换单独收益只在固定目标通过。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-295 频移分量学习](evidence/EXP-INV-295-频移分量学习.md) | 分类型缩放改善当步平均选择损失，分量学习未通过固定双频三项对照。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-296 首次分歧选路径](evidence/EXP-INV-296-首次分歧选路径.md) | 全区回放中，首次分歧的分类型校准未提高整条路径的覆盖得分。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-297 交换路径持续反超](evidence/EXP-INV-297-交换路径持续反超.md) | 固定双频首次落后的 11 例次步全部反超，10 例保持到第 24 步，拓宽带隙是主要线索。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-298 两步交换交叉干预](evidence/EXP-INV-298-两步交换交叉干预.md) | 自选修改量时连续交换平均得分最高，但交换边际收益递减，修改量也更大。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-299 两步等量交换对照](evidence/EXP-INV-299-两步等量交换对照.md) | 每步固定修改 32 或 64 个像素时，连续交换均提高平均覆盖得分，覆盖数量未稳定增加。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-300 等量两步全区验证](evidence/EXP-INV-300-等量两步全区验证.md) | 连续交换在两档均提高全区覆盖相对带宽得分，中心偏差也更大。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-301 等量交换带边分解](evidence/EXP-INV-301-等量交换带边分解.md) | 连续交换额外扩宽主要来自 B4 最低频率上移，第二步增益随前一步和对照方向变化。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-302 同状态增减方向对照](evidence/EXP-INV-302-同状态增减方向对照.md) | 增减等权后，连续交换的额外扩宽优势在两档都反转。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-303 宽度与对准的决策分解](evidence/EXP-INV-303-宽度与对准的决策分解.md) | 按场预测最大化目标裕量可改善四点裕量，但两档覆盖得分均下降。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-304 调频裕量独立起点](evidence/EXP-INV-304-调频裕量独立起点.md) | 65536 个新起点中 64 个通过四点初筛和排重，按预定顺序取前 32 个。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-305 带边联合误差与覆盖决策](evidence/EXP-INV-305-带边联合误差与覆盖决策.md) | 留起点回放中联合误差排序与原场均命中 231 次，平均覆盖得分下降。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-306 独立起点双目标裕量选择](evidence/EXP-INV-306-独立起点双目标裕量选择.md) | 独立四点裕量比较通过，覆盖带宽得分下降。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-307 全区交换收益的带边来源](evidence/EXP-INV-307-全区交换收益的带边来源.md) | 等距时两侧的带宽收益差缩小，B4 上移与 B3 下移的贡献方向相反。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-308 终点改动量与选址贡献](evidence/EXP-INV-308-终点改动量与选址贡献.md) | 加入初始场位置后，两组全区带边误差均未稳定下降。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-309 沿途场更新与带边响应](evidence/EXP-INV-309-沿途场更新与带边响应.md) | 沿途更新场并重选极值的平均误差最低，等距组未通过全部比较。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-310 两步编辑的场变化位置](evidence/EXP-INV-310-两步编辑的场变化位置.md) | 更新场能改善第二步带边预测，近邻贡献是否大于远处仍不确定。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-311 相邻修改的场响应学习](evidence/EXP-INV-311-相邻修改的场响应学习.md) | 前一步几何历史的额外收益未通过检验。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-312 更新场的局部几何消融](evidence/EXP-INV-312-更新场的局部几何消融.md) | 周围介质占比改善开发集带边预测，覆盖命中数未增加。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-313 邻域响应独立迁移](evidence/EXP-INV-313-邻域响应独立迁移.md) | 原介质邻域降低新起点带边误差，设计收益待全区验证。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-314 同量选址的邻域模型迁移](evidence/EXP-INV-314-同量选址的邻域模型迁移.md) | 迁移后完整邻域模型的预测和选址均退步，能量校准更稳。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-315 局部频移方向与选址](evidence/EXP-INV-315-局部频移方向与选址.md) | 增料从分散变集中后，冻结模型在 1477 个动作上预测了反向频移。限幅恢复大部分选址表现。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-316 近等场能量的介质邻域配对](evidence/EXP-INV-316-近等场能量的介质邻域配对.md) | 在同量、相近场能量的动作中，周围介质占比高时，增料降频更多，减料升频更少。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-317 集中选址与邻域独立验证](evidence/EXP-INV-317-集中选址与邻域独立验证.md) | 集中修改复现介质邻域关联，选址带宽收益仍不确定。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-318 邻域与极值选点](evidence/EXP-INV-318-邻域与极值选点.md) | 两带较大选点错误减少，平均选点损失的区间仍含零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-319 独立极值选点验证](evidence/EXP-INV-319-独立极值选点验证.md) | 四点内 B3 极值定位损失降低，B4 未改善。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-320 独立双目标全区复核](evidence/EXP-INV-320-独立双目标全区复核.md) | 全区配对的 26 个起点上，两档裕量选择均胜过覆盖与固定交换，覆盖带宽得分较低。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-321 学习选址的全区收益](evidence/EXP-INV-321-学习选址的全区收益.md) | 完整邻域在两种选择任务上均未稳定超过能量和原场。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-322 等量交换的全区漏差](evidence/EXP-INV-322-等量交换的全区漏差.md) | 两档收益主要来自共同命中的带宽差，补点削弱了 64 档的优势。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-323 交换展宽与对准的逐例权衡](evidence/EXP-INV-323-交换展宽与对准的逐例权衡.md) | 两档分别有 42/64 和 47/62 个请求同时展宽和偏离目标。原场选路未稳定超过固定交换。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-324 两侧带边的选址贡献](evidence/EXP-INV-324-两侧带边的选址贡献.md) | 12 组改选中，两个模型对双方推荐的极值位置判断都相同。两侧频移都有改进空间。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-325 等预算候选短名单](evidence/EXP-INV-325-等预算候选短名单.md) | 每组复核前三名，完整邻域保留 182 组最优，能量模型保留 177 组，差异集中在增料。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-326 独立短名单验证](evidence/EXP-INV-326-独立短名单验证.md) | 完整邻域在 192 组中保留 176 个最优修改，前三名损失未稳定低于仅能量与原公式。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-327 介质邻域与候选频移差](evidence/EXP-INV-327-介质邻域与候选频移差.md) | 增料候选的 B3 方向错误率从 10.24% 降至 8.83%，改选的实际带宽优势也来自 B4。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-328 展宽与调频互补选择](evidence/EXP-INV-328-展宽与调频互补选择.md) | 中心偏差规则在四点保住全部最大裕量，但有 89 个状态损失覆盖带宽，均为原样已命中。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-329 按覆盖状态选择修改](evidence/EXP-INV-329-按覆盖状态选择修改.md) | 四点回放中，简单切换将覆盖带宽遗漏从 89 组降到 10 组，交付裕量也下降。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-330 保留原样裕量的展宽](evidence/EXP-INV-330-保留原样裕量的展宽.md) | 四点回放中，按中心偏差筛选并保留原样裕量，得到全部 226 次严格双改善。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-331 中心偏差与方向误判](evidence/EXP-INV-331-中心偏差与方向误判.md) | 旧批次三次调频方向判反均来自四点外的带边，已冻结新批次复核名单。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-332 学习调频补点](evidence/EXP-INV-332-学习调频补点.md) | 八个学习补点在 208 次配对中误判一次方向，轴向补点误判三次。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-333 留起点补点与设计选择](evidence/EXP-INV-333-留起点补点与设计选择.md) | 留出起点后，学习中心补点仍有三次方向判反。两组四点选错设计都源于虚假覆盖。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-334 虚假覆盖的局部场归因](evidence/EXP-INV-334-虚假覆盖的局部场归因.md) | 两例原始场均能排对限制点频率，仍不足以判断目标覆盖。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-335 临界越界的定点复核](evidence/EXP-INV-335-临界越界的定点复核.md) | 请求 51 的单向路径四档均越界，最小越界量略大于极差。请求 9 仍未判定。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-336 同源设计的带边位置迁移](evidence/EXP-INV-336-同源设计的带边位置迁移.md) | 新批次借用原样的 9 网格带边位置，将虚假覆盖从固定补点的 22 次降至 6 次，未通过稳定设计改善判据。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-337 同源带边迁移误差分解](evidence/EXP-INV-337-同源带边迁移误差分解.md) | 同源补点捕获的误差主要来自同点和邻点。请求 8 等介质量的两个终点发生远距离 B4 换位。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-338 等面积换位与目标修复](evidence/EXP-INV-338-等面积换位与目标修复.md) | 等量增减各 16 像素能定向改变两点排序，但该动作未覆盖 0.44。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-339 空气区域合并与带边换位](evidence/EXP-INV-339-空气区域合并与带边换位.md) | 同一位置打通两大空气孔，两档仅一档换位。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-340 通道回填与邻位对照](evidence/EXP-INV-340-通道回填与邻位对照.md) | 回填通道在 64 像素组改变一对波矢排序，另一对没有翻转，且邻位也能产生更强效应。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-341 由四点频移重选带边](evidence/EXP-INV-341-由四点频移重选带边.md) | 开发样本中沿用同源两点已捕获 9 网格全部带边极值，四点频移学习未改变路径选择。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-342 跨网格带边补点](evidence/EXP-INV-342-跨网格带边补点.md) | 两种跨网格方案均纠正请求 51 的路径选择，学习版平均带边误差较低但比插值多一次虚假覆盖。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-343 分圈介质响应与选址](evidence/EXP-INV-343-分圈介质响应与选址.md) | 三圈模型与一圈模型的前三名带宽损失相同，首选损失下降但区间跨零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-344 全边界主动选址](evidence/EXP-INV-344-全边界主动选址.md) | 三圈全边界首选带宽超过同模型随机池首选，未稳定超过全边界能量和一圈方法。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-345 调频有效区间与展宽](evidence/EXP-INV-345-调频有效区间与展宽.md) | 开发组 64 个请求仅 9 个具备双改善机会，其余均存在带隙但目标在所有可选带隙之外。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-346 六步调频与重启对照](evidence/EXP-INV-346-六步调频与重启对照.md) | 同预算六步连续修改命中 25/64，重启 12/64，仅能量连续修改也命中 25/64。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-347 六步调频终点全区复核](evidence/EXP-INV-347-六步调频终点全区复核.md) | 137 个终点完成 MPB，5 个未决。28 个完整起点上连续优于重启，未确认三圈独立增益。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-348 六步选址首次分歧](evidence/EXP-INV-348-六步选址首次分歧.md) | 同向等面积分歧中三圈候选当轮领先 28/31，六步后领先 14/31。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-349 分歧后交换调频策略](evidence/EXP-INV-349-分歧后交换调频策略.md) | 首次分歧用仅能量、后续用三圈命中 27/64，两种模型各自连续使用均为 25/64，未确认稳定收益。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-350 调频反超与带边竞争](evidence/EXP-INV-350-调频反超与带边竞争.md) | 14 个反超请求归并为 9 对路径，8 对固定前轮限制位置仍反超，全部请求命中状态相同。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-351 分叉后的候选位置覆盖](evidence/EXP-INV-351-分叉后的候选位置覆盖.md) | 九对反超路径中对方所选动作均未出现在三圈候选池，四对可由原生成器复现。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-352 补回遗漏的调频动作](evidence/EXP-INV-352-补回遗漏的调频动作.md) | 同位置修改移到另一条路径后四个起点的裕量收益均缩小，三圈只改选一次，无新增命中。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-353 交叉调频全区复核](evidence/EXP-INV-353-交叉调频全区复核.md) | 仅能量先选、三圈接手确认 25/64，起点 16 和 28 保持收益，未确认整体优势。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-354 共享随机位置六步调频](evidence/EXP-INV-354-共享随机位置六步调频.md) | 三圈连续命中 28/64，重启 12/64，仅能量 25/64。连续收益复现，模型优势未通过。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-355 三例调频展宽与等量减料](evidence/EXP-INV-355-三例调频展宽与等量减料.md) | 起点 29 第五步等量减料，原上带边场能量占比接近，频移相差 0.00220。全区复现第五步差异。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-356 等量修改的邻域与频移](evidence/EXP-INV-356-等量修改的邻域与频移.md) | 起点 29 方向预测主要来自外圈空气组成，另 32 个起点等量减 64 像素只有 16 次同向。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-357 固定中心扩大减料](evidence/EXP-INV-357-固定中心扩大减料.md) | 固定中心后单位面积优势减小，绝对频移差未确认下降。原场能量密度与响应效率需分开。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-358 小改响应预测大改选址](evidence/EXP-INV-358-小改响应预测大改选址.md) | 小改频移按原场能量比例放大，首选上带边损失均值降低但区间跨零。按带宽重排后 20 个起点换位。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-359 目标换位全区复核](evidence/EXP-INV-359-目标换位全区复核.md) | 两个选定案例分别显示保留原样和按上带边选址对目标频率的价值。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-360 减料路径场重分布](evidence/EXP-INV-360-减料路径场重分布.md) | 起点 29 原场排序反向，对数介电常数中点复现频移差。开发配对中点排序符合 62/64。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-361 重叠减料的组合效应](evidence/EXP-INV-361-重叠减料的组合效应.md) | 九对中四对加入相同减料区后升频排序翻转，起点 29 的组合项差为 0.002070。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-362 交叉共区与减料选址](evidence/EXP-INV-362-交叉共区与减料选址.md) | 相邻减料区的组合效应更强，距离加权模型未改善四点选址。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-363 调频未决分项复核](evidence/EXP-INV-363-调频未决分项复核.md) | 五个终点全部补判，三圈连续命中 25 个，重启 12 个，未证实三圈相对简单连续方法的优势。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-364 场方向与分步选址](evidence/EXP-INV-364-场方向与分步选址.md) | 近端组合项的符号与原场梯度方向有关，分步重算未稳定超过合并拟合。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-365 方向效应跨起点复验](evidence/EXP-INV-365-方向效应跨起点复验.md) | 换起点后方向模型降低组合项误差，原场八选一的上带边损失未通过双基线判据。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-366 方向规律新起点](evidence/EXP-INV-366-方向规律新起点.md) | 65536 个周期随机场中 54 个通过四点开隙初筛和近重复排查，前 32 个进入选址验证。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-367 单项实算与方向修正](evidence/EXP-INV-367-单项实算与方向修正.md) | 新起点的方向模型仍能区分增强和抵消，带宽选址损失差的区间跨零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-368 方向修正全区复核](evidence/EXP-INV-368-方向修正全区复核.md) | 方向修正相对直接相加和距离修正均未稳定展宽。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-369 组合频移与局部场重分布](evidence/EXP-INV-369-组合频移与局部场重分布.md) | 256 个近端组合中 254 个以场能占比变化项为主，方向关系仍有例外。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-370 单项场差预测组合](evidence/EXP-INV-370-单项场差预测组合.md) | 起点导数修正降低部分带宽损失，单一拟合系数未稳定超过未经标定的导数。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-371 双向单项场修正](evidence/EXP-INV-371-双向单项场修正.md) | 交换两个区域后取平均，三批四点带宽损失均低于单向 A，未稳定超过两个对照。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-372 双向修正全区补算](evidence/EXP-INV-372-双向修正全区补算.md) | 双向修正在原场方向分歧中七胜两负，四个区间均跨零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-373 选址补算中点与终点](evidence/EXP-INV-373-选址补算中点与终点.md) | 两次四点求解优先用于前两名终点，256 次回放中选对 253 次。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-374 有限预算双终点复核](evidence/EXP-INV-374-有限预算双终点复核.md) | 复核四分之一请求时，学习法选对 246 次，未稳定超过前两名差距规则。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-375 保留起点补算分配](evidence/EXP-INV-375-保留起点补算分配.md) | 22 个保留起点上复核 11 个请求，最小差距规则选对 43/44，学习法 42/44。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-376 排序与补算交叉验证](evidence/EXP-INV-376-排序与补算交叉验证.md) | 复核四分之一请求时双向修正两批均降低四点带宽损失，后批单换排序的区间跨零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-377 双向补算全区展宽](evidence/EXP-INV-377-双向补算全区展宽.md) | 后批 21 个可判起点上，双向排序加补算比原样展宽，但未稳定超过相同排序不补算。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-378 换位与调频全区干预](evidence/EXP-INV-378-换位与调频全区干预.md) | 请求 8 的等面积定向交换使 M 失去最低位置，压低 X 的对照则恢复 0.44 覆盖，两项作用分离。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-379 独立双目标未决复核](evidence/EXP-INV-379-独立双目标未决复核.md) | 补算后 31 个起点可配对，248 次比较均保持增料、交换、减料的带边顺序。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-380 调频与对称覆盖范围](evidence/EXP-INV-380-调频与对称覆盖范围.md) | 64 像素组两法均命中 92 次，目标左右各 1% 同时覆盖为 87 与 47 次。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-381 等面积调频与换位兼容性](evidence/EXP-INV-381-等面积调频与换位兼容性.md) | 九组联合设计没有同时满足两项目标，新边界 48 对时的两点频差接近零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-382 竞争临界点场更新](evidence/EXP-INV-382-竞争临界点场更新.md) | 主例等面积替换后两种场均使五点目标兼容，更新场在三档分辨率的较小分数均更高。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-383 竞争临界点全区复核](evidence/EXP-INV-383-竞争临界点全区复核.md) | 12 个结构的第四带最低点都在 Γ。主例更新场后仍不及原样的目标裕量。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-384 原样与修改的采样偏差](evidence/EXP-INV-384-原样与修改的采样偏差.md) | 只加密修改时有 11 次误保原样。原样按同一网格评分后误保归零，仍有一次选错修改。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-385 优先复核暂优方案](evidence/EXP-INV-385-优先复核暂优方案.md) | 62 点回放中，允许复核原样后选错两次，均漏估请求 48 等面积交换的 B3 峰。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-386 带边残差与逐点复核](evidence/EXP-INV-386-带边残差与逐点复核.md) | 开发组中，逐点残差更新纠正一个旧错误，但总误选从两次升到五次。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-387 交换与增料的同点比较](evidence/EXP-INV-387-交换与增料的同点比较.md) | 208 个开发状态中 168 个共享 B3 峰位。给两个修改补齐共同测点后，固定点序误选从两次降至一次。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-388 介质包含与交换优势区间](evidence/EXP-INV-388-介质包含与交换优势区间.md) | 交换在 26 个状态下获得最大裕量。四点补原样峰谷使三选一错误从七次降至一次，粗网格补点仍错五次。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-389 双区减料的调频门槛](evidence/EXP-INV-389-双区减料的调频门槛.md) | 后批 53 个可判修改中，补原样峰位降低调频门槛误差，两个固定目标下的决定均未改变。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-390 按实际竞争点选址](evidence/EXP-INV-390-按实际竞争点选址.md) | 以 Γ 替换 Q 参与等面积选址，新边界 48 对的五点兼容分数从 0.000329 提高到 0.000487。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-391 双区减料未决补算](evidence/EXP-INV-391-双区减料未决补算.md) | 补算后 22 个起点全部可判，双向补算仍未胜过双向不补算。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-392 实际竞争点选址全区复核](evidence/EXP-INV-392-实际竞争点选址全区复核.md) | 四组 Γ 选址均同时实现换位与覆盖，主例分数增量未超过误差和。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-393 全区与已知偏移点合并](evidence/EXP-INV-393-全区与已知偏移点合并.md) | 已知偏移点在两个回填结构中低于原全区采样最低值，同点复算一致，目标覆盖不变。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-394 几何与带边响应残差](evidence/EXP-INV-394-几何与带边响应残差.md) | 已知 208 次中几何残差回归未减误选。替换原样第三带峰值可纠正五次中的四次。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-395 优先校准第三带峰位](evidence/EXP-INV-395-优先校准第三带峰位.md) | 62 点内优先校准原样第三带，误选从五次降到一次，学习未胜过周期核。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-396 几何响应闭环调频](evidence/EXP-INV-396-几何响应闭环调频.md) | 四点调频从原样一例提升至二十九例，几何校正未稳定胜过物理裕量。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-397 闭环调频全区验证](evidence/EXP-INV-397-闭环调频全区验证.md) | 八步调频全区复核中几何和频谱各覆盖 28 个请求，未证明几何学习增益 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-398 同一修改的响应与选择](evidence/EXP-INV-398-同一修改的响应与选择.md) | 703 对修改中频谱校正降低带边误差，加入邻域几何后未稳定改善选择。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-399 相邻增料的方向效应](evidence/EXP-INV-399-相邻增料的方向效应.md) | 同一空气块内增加两点，沿第三带场梯度较弱的坐标轴排列，四点峰值平均降得更多。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-400 场方向指导增料选址](evidence/EXP-INV-400-场方向指导增料选址.md) | 加入场方向信息后，开发组逐起点留一的二十四选一误选从九次降到三次。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-401 冻结方向模型的跨起点验证](evidence/EXP-INV-401-冻结方向模型的跨起点验证.md) | 64 个起点均呈弱轴排列平均降频更大，方向模型超过两项预设基线，未胜事后弱轴规则。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-402 弱轴选址的方向性边界](evidence/EXP-INV-402-弱轴选址的方向性边界.md) | 弱轴筛选在方向明显的块中漏选较少，两次例外均伴随峰位转移。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-403 四点竞争峰联合选址](evidence/EXP-INV-403-四点竞争峰联合选址.md) | 联合峰位在 96 个已知起点上改对四次、改错一次，对同模型原峰位的优势未通过。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-404 双峰临界结构开隙](evidence/EXP-INV-404-双峰临界结构开隙.md) | 双峰临界起点中联合预测降低四点降频遗憾，组合优化新增三次四点开隙。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-405 临界开隙全区复核](evidence/EXP-INV-405-临界开隙全区复核.md) | 四点阳性的四个起点中两例全区保守开隙，三法均能实现 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-406 开隙选址与增料数量拆分](evidence/EXP-INV-406-开隙选址与增料数量拆分.md) | 固定增料数量后四档联合选址平均带隙宽度均提升，原总差约 37% 来自选址。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-407 方向与竞争峰多步开隙](evidence/EXP-INV-407-方向与竞争峰多步开隙.md) | 四点八步联合正宽 30 例，固定峰谷 29 例，平均差未通过 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-408 七例多步开隙分歧复核](evidence/EXP-INV-408-七例多步开隙分歧复核.md) | 七个分歧起点中联合保守开隙两例，固定一例，三例存在区内漏峰 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-409 同状态竞争峰决策复核](evidence/EXP-INV-409-同状态竞争峰决策复核.md) | 同状态下联合选址减少第三带换峰损失，但八步路径差抵消单步优势 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-410 锁定逐步增料的竞争峰搜索](evidence/EXP-INV-410-锁定逐步增料的竞争峰搜索.md) | 逐步锁定增料后平均宽度改善，四点正宽 28 例，未通过双对照 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-411 累计增料上限复算](evidence/EXP-INV-411-累计增料上限复算.md) | 八档增料上限下联合方法平均宽度更高，放宽至 64 像素时优势消失 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-412 新起点双峰临界筛查](evidence/EXP-INV-412-新起点双峰临界筛查.md) | 新种子初筛保留 33 个未重复的双峰临界起点 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-413 新起点受限增料搜索](evidence/EXP-INV-413-新起点受限增料搜索.md) | 新起点受限增料下联合正宽 11 例，未稳定优于固定峰谷 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-414 受限增料新起点全区复核](evidence/EXP-INV-414-受限增料新起点全区复核.md) | 33 个新起点上三法各有三个保守新增，联合对固定峰谷的宽度优势未确认 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-415 移动带边邻域调频](evidence/EXP-INV-415-移动带边邻域调频.md) | 十八号固定与移动邻域同一终点，十一号移动方案漏失 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-416 带边邻域调频全区复核](evidence/EXP-INV-416-带边邻域调频全区复核.md) | 固定邻域在四例均覆盖目标，修复十八号，移动邻域丢失十一号 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-417 十八号增减料与区内峰谷](evidence/EXP-INV-417-十八号增减料与区内峰谷.md) | 十八号主要靠带隙中心回调，增减料直接相加高估目标裕量 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-418 增减料组合与带边误差拆分](evidence/EXP-INV-418-增减料组合与带边误差拆分.md) | 增减料组合的目标收益可反转，带边相加平均低估实算裕量 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-419 区内竞争峰引导开隙](evidence/EXP-INV-419-区内竞争峰引导开隙.md) | 纳入区内峰后十五例中十四例局部宽度改善，正宽仍仅一例 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-420 区内竞争峰选址全区验证](evidence/EXP-INV-420-区内竞争峰选址全区验证.md) | 纳入区内峰后十五例全区宽度均改善，正宽仍一例 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-421 等面积增减料的距离与组合预测](evidence/EXP-INV-421-等面积增减料的距离与组合预测.md) | 近端组合频率残差约为远端十倍，逐点重选未确认选择优势 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-422 单向修改模态联合预测组合响应](evidence/EXP-INV-422-单向修改模态联合预测组合响应.md) | 单向模态联合投影降低组合频率误差，选择损失差区间仍触零 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-423 交换配对与近端频移衰减](evidence/EXP-INV-423-交换配对与近端频移衰减.md) | 固定增减位置后近配净频移更弱，修正减少预测误差，未确认选址收益 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-424 固定带边邻域调频扩展](evidence/EXP-INV-424-固定带边邻域调频扩展.md) | 固定邻域扩展组十四对终点相同，另四对两升两降，七号失去采样覆盖 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-425 交叉组合的模态选址](evidence/EXP-INV-425-交叉组合的模态选址.md) | 模态投影在四选一中选对三十一组，损失改善区间仍跨零 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-426 固定邻域调频扩展全区复核](evidence/EXP-INV-426-固定邻域调频扩展全区复核.md) | 固定邻域调频在十七对有效终点上保守覆盖持平，七号未决 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-427 多组合选址独立起点](evidence/EXP-INV-427-多组合选址独立起点.md) | 四点正宽的五十八例通过起点隔离，按种子取前四十八例 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-428 十六种交换的模态选择](evidence/EXP-INV-428-十六种交换的模态选择.md) | 扩大交换候选池改善四点带隙，投影相对逐点相加的优势未过门槛 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-429 十六种交换选址全区复核](evidence/EXP-INV-429-十六种交换选址全区复核.md) | 十六组合投影优于小候选池的宽度信号未转化为安全正宽优势 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-430 七号末步增料量与选址](evidence/EXP-INV-430-七号末步增料量与选址.md) | 七号两条路径的末步增料效果相反，固定路径第七步已双侧越界 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-431 七号提前保留上带边余量](evidence/EXP-INV-431-七号提前保留上带边余量.md) | 七号提前保护上带边改善两档网格裕量，但没有恢复覆盖 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-432 区内峰选址双向锁量](evidence/EXP-INV-432-区内峰选址双向锁量.md) | 逐步固定增料量后，区内峰选址在两套日程下均改善十三点宽度 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-433 锁量区内峰选址全区复核](evidence/EXP-INV-433-锁量区内峰选址全区复核.md) | 固定每步增料量后跟踪区内峰在两套日程均改善全区宽度 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-434 双向调节竞争带边开隙](evidence/EXP-INV-434-双向调节竞争带边开隙.md) | 等面积交换在十五例均使两带边向外移动，方向自由法未通过整体优势检验 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-435 双向调节开隙全区复核](evidence/EXP-INV-435-双向调节开隙全区复核.md) | 等面积交换在十四个共同有效起点均改善两侧带边，自由法未胜出 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-436 等面积开隙的增减料拆分](evidence/EXP-INV-436-等面积开隙的增减料拆分.md) | 标记组增减料位置分别作用于两个带边，等面积交换优于局部邻居数匹配的随机位置 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-437 等面积开隙独立起点筛查](evidence/EXP-INV-437-等面积开隙独立起点筛查.md) | 连续新种子中四十八个双峰临界起点通过近重复检查 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-438 等面积开隙新起点对照](evidence/EXP-INV-438-等面积开隙新起点对照.md) | 新起点中等面积交换多数双侧改善，对只减法的宽度优势尚不确定 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-439 等面积开隙新起点全区复核](evidence/EXP-INV-439-等面积开隙新起点全区复核.md) | 45 组中交换使 40 组双侧改善，保守新增 28 组。三组原样采样未决，未通过整体判据。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-440 交换选址与区内峰压低](evidence/EXP-INV-440-交换选址与区内峰压低.md) | 选址交换比匹配随机交换更能缩小区内峰超额，七号暴露四点参照换位 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-441 近中心加密与均匀采样](evidence/EXP-INV-441-近中心加密与均匀采样.md) | 等点数下近中心加密使平均宽度高估降低约 72%，两法均无假正宽。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-442 等量恢复移除片段](evidence/EXP-INV-442-等量恢复移除片段.md) | 恢复片段可改变竞争峰位置，但多数起点的第四带谷下降更多 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-443 初始场选择增减料方向](evidence/EXP-INV-443-初始场选择增减料方向.md) | 初始场外推在 45 组中得到 27 个保守正宽，低于等面积交换与方向自由的 28 个。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-444 未开隙结构续搜与峰位更新](evidence/EXP-INV-444-未开隙结构续搜与峰位更新.md) | 19 组失败结构续搜时，更新峰位后有 8 组正宽，沿用旧点有 7 组。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-445 等半径对角与轴向竞争点选址](evidence/EXP-INV-445-等半径对角与轴向竞争点选址.md) | 对角选址减少局部误判，三法加密后均为 29 个正宽。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-446 对角谐波差与频率分裂](evidence/EXP-INV-446-对角谐波差与频率分裂.md) | 单一对角谐波差未能稳定预测交换后的两方向频差变化 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-447 对角竞争预警新起点筛查](evidence/EXP-INV-447-对角竞争预警新起点筛查.md) | 新批 131072 个随机场有 78 个入围，去重后全部保留。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-448 对角竞争预警与新结构设计](evidence/EXP-INV-448-对角竞争预警与新结构设计.md) | 新起点上对角点反超预警通过，三法各有 40 个正宽，设计优势未通过。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-449 原样选点识别终点漏峰](evidence/EXP-INV-449-原样选点识别终点漏峰.md) | 追加一个原样选出的对角点，纠正 14 次假正宽中的 6 次，优于等半径轴向点。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-450 峰位更新续搜全区复核](evidence/EXP-INV-450-峰位更新续搜全区复核.md) | 19 组全区复核中，更新峰位后平均宽度提高 0.000423，两法均确认 7 组开隙。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-451 更新峰位的增减料交叉干预](evidence/EXP-INV-451-更新峰位的增减料交叉干预.md) | 36 号只替换增料位置已有有限点正宽，只替换减料位置接近零，联合替换更宽。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-452 新起点更新峰位续搜](evidence/EXP-INV-452-新起点更新峰位续搜.md) | 78 个新起点中，更新峰位得到 62 个正宽，沿用旧点得到 58 个。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-453 等面积单位置替换与带边归因](evidence/EXP-INV-453-等面积单位置替换与带边归因.md) | 36 号筛得两个增料与五个减料位置，六组有候选，未证明多位置组合有效。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-454 增减位置交叉终点全区复核](evidence/EXP-INV-454-增减位置交叉终点全区复核.md) | 两种单侧位置替换各确认 3 组正宽，36 号两种均未决。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-455 新起点对角预警全区复核](evidence/EXP-INV-455-新起点对角预警全区复核.md) | 全区复核支持对角反超预警和五点纠错，三种设计各确认 38 组保守开隙。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-456 位置替换效应的跨结构学习](evidence/EXP-INV-456-位置替换效应的跨结构学习.md) | 八组留一时，几何与场联合模型未超过更新点的物理响应规则。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-457 候选位置组合加密检验](evidence/EXP-INV-457-候选位置组合加密检验.md) | 六组筛选组合均优于匹配随机替换，正宽次数相同，36 号仍为负宽。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-458 等面积位置评分跨起点迁移](evidence/EXP-INV-458-等面积位置评分跨起点迁移.md) | 联合模型得到 60 个正宽，低于始终更新的 62 个，未通过迁移判据。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-459 更新峰位的双带边响应分解](evidence/EXP-INV-459-更新峰位的双带边响应分解.md) | 第三带峰平均下降 0.000289，贡献超过第四带的检验未通过。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-460 新起点更新与固定峰位全区对照](evidence/EXP-INV-460-新起点更新与固定峰位全区对照.md) | 76 对共同有效终点中，更新峰位使平均宽度增加 0.000299，两组分辨率未决。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-461 保留旧峰的等点数续搜](evidence/EXP-INV-461-保留旧峰的等点数续搜.md) | 保留旧峰改善 29967，整批正宽仍为 62，平均宽度优势未通过。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-462 局部边界与多峰响应迁移](evidence/EXP-INV-462-局部边界与多峰响应迁移.md) | 局部几何校准使频移误差比仅分增减校准下降 8.3%，正宽数仍为 60。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-463 邻接响应分项消融](evidence/EXP-INV-463-邻接响应分项消融.md) | 删去增料点异相邻数会提高频移误差，减料点和共同改动邻数未见同等证据。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-464 等场强增料邻接干预](evidence/EXP-INV-464-等场强增料邻接干预.md) | 匹配初始场能量后，两邻增料点平均使第三带频率下降更多，256 网格有 54/78 组同向。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-465 邻接校准指导等面积选址](evidence/EXP-INV-465-邻接校准指导等面积选址.md) | 邻接校准比直接更新多一例正宽，平均宽度优势未通过两项联合判据。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-466 邻接规律预留新起点](evidence/EXP-INV-466-邻接规律预留新起点.md) | 131072 个新随机场中四点筛查入围 68 个，去重后保留 67 个。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-467 邻接降幅新起点复核](evidence/EXP-INV-467-邻接降幅新起点复核.md) | 新起点有 66 组匹配，两邻位置的平均第三带频降在细网格上比一邻大 32%。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-468 邻接校准独立新结构设计](evidence/EXP-INV-468-邻接校准独立新结构设计.md) | 邻接倍率在新批增加两个净正宽，平均增宽未通过联合判据 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-469 对角漏判归因与响应选点](evidence/EXP-INV-469-对角漏判归因与响应选点.md) | 对角五点的九次假正宽均漏第三带峰。末步前峰位选点降至六次，邻接校准无额外改善。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-470 邻接效应随介电反差的变化](evidence/EXP-INV-470-邻接效应随介电反差的变化.md) | 两邻与一邻的归一化频降差从弱干预的 0.004 扩大到完整填充的 0.299。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-471 邻接选址的带边损失分解](evidence/EXP-INV-471-邻接选址的带边损失分解.md) | 邻接校准唯一损失的 73783 在十三点漏掉第三带峰，第四带谷没有变化。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-472 新起点介电反差与能量重分布](evidence/EXP-INV-472-新起点介电反差与能量重分布.md) | 66 对新位置复现反差放大现象，半程两邻位置局部能量占比平均升至原值的 1.37 倍。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-473 等场强增料的双带边响应](evidence/EXP-INV-473-等场强增料的双带边响应.md) | 第四带也出现超出一阶预测的邻接差异，固定两点净增宽区间跨零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-474 更新峰位终点分辨率敏感性](evidence/EXP-INV-474-更新峰位终点分辨率敏感性.md) | 固定原峰谷后，78 对均通过 192 至 320 网格检查，仅 13149 保守闭隙转开隙。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-475 双带邻接校准等面积设计](evidence/EXP-INV-475-双带邻接校准等面积设计.md) | 两条带共用 1.24 系数比只修正第三带平均少增宽 65.1 个百万分之一。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-476 局部形状预测增料响应](evidence/EXP-INV-476-局部形状预测增料响应.md) | 三乘三形状预测将频降绝对误差从 32.5 降至 17.1 个百万分之一，排序正确 59/66。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-477 直角两侧对角格干预](evidence/EXP-INV-477-直角两侧对角格干预.md) | 直角侧格提高中心增料的归一化频降，135 例两方向均同向，实际频降未在两批都通过。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-478 局部形状学习指导等面积设计](evidence/EXP-INV-478-局部形状学习指导等面积设计.md) | 只校正第三带的正宽数较多，双带形状校正未通过联合比较 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-479 第三带形状系数跨带迁移](evidence/EXP-INV-479-第三带形状系数跨带迁移.md) | 第三带学到的局部形状系数降低了两点宽度误差，第四带降幅优势未通过。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-480 直角对角格第四带复验](evidence/EXP-INV-480-直角对角格第四带复验.md) | 第四带复现直角侧格对归一化频降的影响，净增宽仅第二批通过。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-481 按峰位转移方向选择续搜点](evidence/EXP-INV-481-按峰位转移方向选择续搜点.md) | 第三带峰从四点移到四点外的 15 例全部受益于更新，反向保留旧峰只改变 29967。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-482 新起点峰位移出四点复验](evidence/EXP-INV-482-新起点峰位移出四点复验.md) | 原峰移出四点后更新搜索位置在新批十五例中十四例增宽 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-483 第四带直角弱响应加密](evidence/EXP-INV-483-第四带直角弱响应加密.md) | 第四带第二侧的归一化响应在 55084 加密后仍下降 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-484 形状学习与物理选址同预算对照](evidence/EXP-INV-484-形状学习与物理选址同预算对照.md) | 仅校正第三带的局部形状学习通过两项同预算宽度比较 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-485 直角侧格的原场方向预测](evidence/EXP-INV-485-直角侧格的原场方向预测.md) | 原场能量帮助选侧，加入方向未优于侧格模型和一阶净增宽 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-486 移峰续搜的全区复核](evidence/EXP-INV-486-移峰续搜的全区复核.md) | 更新移峰位置在复核组十五例均增宽，111049 从闭隙转为保守正宽。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-487 移峰前后两带竞争分解](evidence/EXP-INV-487-移峰前后两带竞争分解.md) | 两批移峰后增宽主要来自第三带峰下降，第四带谷下降抵消部分收益 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-488 移峰后双带响应自适应校正](evidence/EXP-INV-488-移峰后双带响应自适应校正.md) | 双带自适应校正新增一个正宽，平均增宽区间跨零 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-489 等面积整步频移学习](evidence/EXP-INV-489-等面积整步频移学习.md) | 用整步交换拟合形状系数使迁移批十三点带宽误差下降约四成 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-490 整步形状学习指导选址](evidence/EXP-INV-490-整步形状学习指导选址.md) | 整步形状校正胜过方向校正，对邻接数和直接更新的优势未达预设标准。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-491 整步系数与直角干预对照](evidence/EXP-INV-491-整步系数与直角干预对照.md) | 整步系数再现直角侧格的平均变化方向，但第四带单格误差增大 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-492 分带拟合与单格迁移](evidence/EXP-INV-492-分带拟合与单格迁移.md) | 分带系数进一步改善整步带宽，第三带单格响应略有退步 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-493 邻近同步修改的响应分解](evidence/EXP-INV-493-邻近同步修改的响应分解.md) | 加入同步邻格特征后整步宽度误差继续下降 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-494 同步邻格交互指导选址](evidence/EXP-INV-494-同步邻格交互指导选址.md) | 交互策略对直接更新平均增宽 0.000332，但未稳定胜过分带形状。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-495 第三带形状选址全区验证](evidence/EXP-INV-495-第三带形状选址全区验证.md) | 全区复核有两组未通过数值检查，形状校正与两邻倍率各有 47 个保守正宽。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-496 第三带形状复验预留起点](evidence/EXP-INV-496-第三带形状复验预留起点.md) | 131072 个候选经四点初筛和周期近重复检查后保留 99 个起点。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-497 预留起点移峰与增料复验](evidence/EXP-INV-497-预留起点移峰与增料复验.md) | 99 个独立起点均完成匹配，两邻增料的第三带平均频降在两档网格约高两成。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-498 第三带形状校正前瞻对照](evidence/EXP-INV-498-第三带形状校正前瞻对照.md) | 99 个独立起点上第三带形状校正通过两项 FEM 对照，正宽数由直接更新的 76 增至 79。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-499 分散竞争点识别漏峰](evidence/EXP-INV-499-分散竞争点识别漏峰.md) | 分散选取峰谷仍漏掉 6297 并引入新假阳性 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-500 等价点换取竞争峰邻域](evidence/EXP-INV-500-等价点换取竞争峰邻域.md) | 替换等价位置后识别 6297 的竞争峰，整体改善集中在少数终点 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-501 竞争峰邻域与形状联合设计](evidence/EXP-INV-501-竞争峰邻域与形状联合设计.md) | 替换重复波矢后两种策略均为三十例正宽，形状校正没有稳定胜过同点原场。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-502 6297等面积双向替换](evidence/EXP-INV-502-6297等面积双向替换.md) | 6297 恢复 3275 后七种补偿在七点均正宽，相邻 3210 仅两种。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-503 中途峰位置与形状收益](evidence/EXP-INV-503-中途峰位置与形状收益.md) | 四点外组新增三个正宽，组间增宽差仍不确定 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-504 峰位条件校正的新批检验](evidence/EXP-INV-504-峰位条件校正的新批检验.md) | 新增三个正宽都在四点外峰组，但两组平均收益差的区间跨零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-505 移峰增宽的跨求解器分解](evidence/EXP-INV-505-移峰增宽的跨求解器分解.md) | 两批移峰案例均由第三带峰下降主导增宽，复核批扣减误差后均值区间跨零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-506 分带形状与交互的设计对照](evidence/EXP-INV-506-分带形状与交互的设计对照.md) | 两种分带策略均胜过单格第三带校正，新增正宽均来自 87801，交互优势未独立成立。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-507 移峰选址的几何与场分解](evidence/EXP-INV-507-移峰选址的几何与场分解.md) | 两批冻结场投影均指向去料选址，尚不能准确预测单例增宽。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-508 移峰后增料与去料的交叉干预](evidence/EXP-INV-508-移峰后增料与去料的交叉干预.md) | 去料选址在两批多数起点增宽，但未证实去料主导，增料的平均贡献反而较大。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-509 分带与交互的关键终点复核](evidence/EXP-INV-509-分带与交互的关键终点复核.md) | 87801 交互终点通过全区正宽判据，分带终点未定，另三例结果各异。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-510 反例6297去料位置的加密复核](evidence/EXP-INV-510-反例6297去料位置的加密复核.md) | 6297 恢复 3275 在七种等面积补偿下均优于恢复 3210，加密后正宽仍为七比二。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-511 分带选址的独立起点验证](evidence/EXP-INV-511-分带选址的独立起点验证.md) | 交互校正通过五项独立起点 FEM 对照，相对第三带形状校正的增宽主要来自第四带谷。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-512 反例6297配对效应分解](evidence/EXP-INV-512-反例6297配对效应分解.md) | 6297 的原去料位置解释四组宽度变异的 80% 至 90%，七点内未发生主峰换位。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-513 反例87801的交换响应与峰竞争](evidence/EXP-INV-513-反例87801的交换响应与峰竞争.md) | 87801 的竞争峰随交换位置切换，原去料位置的主导作用未在两个方向同时复现。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-514 交换估计的起始位置敏感性](evidence/EXP-INV-514-交换估计的起始位置敏感性.md) | 按波矢推算改善 87801 前向选择，反向仍有七组起始行列超过遗憾门槛。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-515 独立形状校正全区复核](evidence/EXP-INV-515-独立形状校正全区复核.md) | 第三带形状校正相对直接更新平均增宽，相对两邻倍率的区间跨零，三种方法保守正宽数相同。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-516 同步邻格交互全区对照](evidence/EXP-INV-516-同步邻格交互全区对照.md) | 全区复核中交互校正的平均增宽在五项比较中均为正，六种方法保守正宽数相同。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-517 邻格去料的时序与终点](evidence/EXP-INV-517-邻格去料的时序与终点.md) | 两批轨迹中交互校正均减少正交相邻的同步和累计去料格对，仍存在反向个例。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-518 交互选址首处分歧](evidence/EXP-INV-518-交互选址首处分歧.md) | 两批首处分歧中，对角去料最常改变选择，共边去料主导的假设未通过。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-519 首处分歧的下一步带边](evidence/EXP-INV-519-首处分歧的下一步带边.md) | 对角去料单项可复现首处分歧的两批子组中，下一步十三点谷值和带宽均提高。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-520 对角去料首步全区检验](evidence/EXP-INV-520-对角去料首步全区检验.md) | 两批有效对角去料分歧的第四带谷和带宽平均增加，三对未决，单例均未超过误差和。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-521 对角去料的简单规则对照](evidence/EXP-INV-521-对角去料的简单规则对照.md) | 硬禁止同时对角去料复现重点子组 47/51 个选择，全部决策仍有 47 次分歧。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-522 对角去料分歧的物理对照](evidence/EXP-INV-522-对角去料分歧的物理对照.md) | 分带校正优于共用系数，尚未稳定超过禁止对角去料。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-523 对角去料双格响应](evidence/EXP-INV-523-对角去料双格响应.md) | 对角双格去料在 50/51 个晶胞中使第四带固定点升幅低于单格相加，52034 例外。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-524 对角去料的四种背景](evidence/EXP-INV-524-对角去料的四种背景.md) | 固定对角位置后，周围两格的材料分布会系统性改变第四带非加性，52034 的残差翻转。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-525 对角双格的场方向](evidence/EXP-INV-525-对角双格的场方向.md) | 场方向改善四背景综合预测，却使原状子组误差上升，未通过预设判据。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-526 对角去料选址迁移](evidence/EXP-INV-526-对角去料选址迁移.md) | 从原始少量双格样本估计的方向权重在两批起点上都使平均选址损失增加。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-527 晶胞内响应差拟合](evidence/EXP-INV-527-晶胞内响应差拟合.md) | 重新估计方向权重后两批的选址损失都下降，区间跨零，直接拟合也有类似收益。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-528 方向选址独立起点](evidence/EXP-INV-528-方向选址独立起点.md) | 新一批随机周期场初筛 76 个，排除近重复后保留 75 个。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-529 独立起点的中途带边](evidence/EXP-INV-529-独立起点的中途带边.md) | 75 个新起点均有同场匹配，两邻增料的第三带固定点平均频降比一邻大约四分之一。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-530 冻结方向权重的新起点选址](evidence/EXP-INV-530-冻结方向权重的新起点选址.md) | 固定方向权重在 75 个新起点中有 14 胜 5 负，两档平均升幅差区间均跨零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-531 对角去料规则的独立闭环对照](evidence/EXP-INV-531-对角去料规则的独立闭环对照.md) | 75 个新起点四组各 55 个正宽。完整交互优于关闭和仅对角，但相对禁止同轮对角去料的区间跨零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-532 临界开隙的跨求解器带边互查](evidence/EXP-INV-532-临界开隙的跨求解器带边互查.md) | 交互和形状两组共五次稀疏正宽转负，补入全区第三带峰位置即可在两档 FEM 复现。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-533 对角去料配对分辨率敏感性](evidence/EXP-INV-533-对角去料配对分辨率敏感性.md) | 原有效的 48 对中有 35 对在三档分辨率均同步抬升谷值和增宽。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-534 网格对齐与带宽差翻转](evidence/EXP-INV-534-网格对齐与带宽差翻转.md) | 对角去料的带宽差在半整数网格上的偏移方向跨三档复现，36044 的增宽符号随网格对齐翻转。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-535 第三带峰局部加密的漏判回放](evidence/EXP-INV-535-第三带峰局部加密的漏判回放.md) | 两轮加密时重选中心纠正五例中的四例，固定中心纠正三例，59410 的形状分支仍漏判。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-536 周期平移与带宽差稳定性](evidence/EXP-INV-536-周期平移与带宽差稳定性.md) | 七个翻转样本的带宽差在 160 网格均对周期平移敏感，128 和 192 对四种平移完全一致。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-537 独立闭环四策略全区复核](evidence/EXP-INV-537-独立闭环四策略全区复核.md) | 75 个独立起点中 74 个共同通过数值门，四策略均有 54 个正宽。完整交互相对禁止对角去料的区间跨零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-538 双峰分配与单峰追踪的前瞻比较](evidence/EXP-INV-538-双峰分配与单峰追踪的前瞻比较.md) | 等预算双峰补点相对单峰追踪降低第三带峰值误差，但没有比原始 287 点减少开隙符号误判。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-539 远端竞争峰的等面积方向干预](evidence/EXP-INV-539-远端竞争峰的等面积方向干预.md) | 两起点的场差干预在 16 组固定点比较中均能翻转第三带峰差。59410 两分支三点开隙，36833 带宽下降。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-540 两峰定向干预的全区复核](evidence/EXP-INV-540-两峰定向干预的全区复核.md) | 59410 的三点开隙未能在全区保持。几何定向干预在四个分支都改变了第三带全区峰的区域归属。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-541 远端峰反向响应的加减料拆分](evidence/EXP-INV-541-远端峰反向响应的加减料拆分.md) | 去料解释两个起点远端频移均值差的约六成。59410 两个大剂量终点的原第三带模态均与第四带重叠更大。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-542 远端双模态连续追踪](evidence/EXP-INV-542-远端双模态连续追踪.md) | 59410 的形状分支仅去料便出现投影反转，交互分支需联合修改。形状分支联合路径未通过相邻步连续性指标。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-543 同源结构的加减料位置互换](evidence/EXP-INV-543-同源结构的加减料位置互换.md) | 59410 的投影差主要取决于原结构。固定动作后两分支的反转仍分别发生在第 10 步和第 46 至 55 步。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-544 原结构差异的双向配对干预](evidence/EXP-INV-544-原结构差异的双向配对干预.md) | 59410 单对交换在 256 网格正向和逆向分别改变原结构间投影差的 63.9% 和 71.2%。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-545 关键位置跨动作反转验证](evidence/EXP-INV-545-关键位置跨动作反转验证.md) | 59410 的位置对在四种后续动作下均使形状侧反转推迟、交互侧反转提前。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-546 关键位置的全区带宽效应](evidence/EXP-INV-546-关键位置的全区带宽效应.md) | 59410 八组交换方向一致，宽度变化均未超过保守误差，全区仍未开隙 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-547 独立设计终点对齐网格复算](evidence/EXP-INV-547-独立设计终点对齐网格复算.md) | 101974 的固定带边对 160 网格敏感。188 个掩膜在四档对齐网格均未超出 0.0005 的跨度。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-548 远端带边迁移的截面追踪](evidence/EXP-INV-548-远端带边迁移的截面追踪.md) | 59410 两分支加入远端截面后均由三点正宽转为负宽。交互分支满足截面峰位平滑判据，形状分支首步超限。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-549 早段远端峰加密追踪](evidence/EXP-INV-549-早段远端峰加密追踪.md) | 加密后两分支均通过截面峰位平滑判据。峰位移动先于原远端参考点的投影反转。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-550 移动测点的等预算闭环设计](evidence/EXP-INV-550-移动测点的等预算闭环设计.md) | 两起点三策略的终点均为 FEM 正宽。跟踪和固定小邻域在四个分支中三个生成相同终点，未通过优势判据。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-551 移动测点设计全区验证](evidence/EXP-INV-551-移动测点设计全区验证.md) | MPB 确认 59410 两分支均由闭隙变为保守正宽，跟踪策略未通过相对固定选点的优势判据。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-552 五轮等面积编辑的全组合归因](evidence/EXP-INV-552-五轮等面积编辑的全组合归因.md) | 五轮编辑的前两轮贡献约六成，59410 两分支均无单一主导开隙轮。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-553 两段共同加料区的等面积替换](evidence/EXP-INV-553-两段共同加料区的等面积替换.md) | 共同两段加料未稳定提高带宽，交互分支第二段替换伴随第三带峰转移。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-554 联合编辑的频谱叠加与极值重选](evidence/EXP-INV-554-联合编辑的频谱叠加与极值重选.md) | 294 点上逐点叠加低估四分支的联合带宽，289 点敏感性检查未通过。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-555 联合编辑共享加密测点复核](evidence/EXP-INV-555-联合编辑共享加密测点复核.md) | 共享加密位置后，四分支均出现以第三带峰为主的频移非加性。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-556 同形加料位置与第三带峰转移](evidence/EXP-INV-556-同形加料位置与第三带峰转移.md) | 同形线段未复现预设的两区切换，目标位置多数峰落在两区之间。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-557 原掩膜补点辨别带边跳变](evidence/EXP-INV-557-原掩膜补点辨别带边跳变.md) | 原掩膜补点后跨区跳变从 16 对降至零，仍保留同向位移，550 开隙符号与 MPB 一致。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-558 固定波矢的联合频移独立验证](evidence/EXP-INV-558-固定波矢的联合频移独立验证.md) | 两起点四分支三档 MPB 均确认五轮联合修改在固定波矢额外压低第三带频率。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-559 联合频移前瞻检验的新起点](evidence/EXP-INV-559-联合频移前瞻检验的新起点.md) | 131072 个新随机场中 77 个满足四点初筛，排除近重复后保留 76 个。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-560 等暴露邻近交换的协同学习](evidence/EXP-INV-560-等暴露邻近交换的协同学习.md) | 相邻交换在 75 个开发起点中仅赢 17 次，平均损失主要来自第四带。学习修正已冻结。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-561 独立起点的协同选址验证](evidence/EXP-INV-561-独立起点的协同选址验证.md) | 新起点上相邻交换整体不利，学习修正降低联合增益误差，并提高固定点选址收益。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-562 协同选址的全区带宽复核](evidence/EXP-INV-562-协同选址的全区带宽复核.md) | 学习组全区带宽高于原样，但对两种选址基线的区间均跨零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-563 避开接触与学习修正的独立比较](evidence/EXP-INV-563-避开接触与学习修正的独立比较.md) | 学习选址在固定波矢超过避开相邻及类别平均规则，仍有 18 次选中相邻交换。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-564 简单避让规则的全区对照](evidence/EXP-INV-564-简单避让规则的全区对照.md) | 全区学习组超过直接避让，但相对类别均值的优势不确定。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-565 独立协同选址的多策略物理复核](evidence/EXP-INV-565-独立协同选址的多策略物理复核.md) | 独立 MPB 上学习选址优于原样，未稳定超过四种选址对照 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-566 固定点选址收益的带边分解](evidence/EXP-INV-566-固定点选址收益的带边分解.md) | 两项固定点相对优势的缩减全部来自第三带峰，原样就有遗漏。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-567 原样补峰的候选重排](evidence/EXP-INV-567-原样补峰的候选重排.md) | 补入原样第三带峰后有17例改变选址，仅换峰与双峰选择完全相同 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-568 补峰重排的全区检验](evidence/EXP-INV-568-补峰重排的全区检验.md) | 原样补峰在全区仍优于原学习，但六组均只打开三个带隙，未通过全部对照 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-569 峰位与交换幅度的开隙检验](evidence/EXP-INV-569-峰位与交换幅度的开隙检验.md) | 旧候选全部重叠的 73 个起点中，扩大交换后有 10 个出现局部正宽 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-570 交换幅度的全区开隙验证](evidence/EXP-INV-570-交换幅度的全区开隙验证.md) | 困难组 7 个起点至少有一个全区 FEM 正宽，最大交换量未能保留全部小幅成功 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-571 多幅度候选独立求解复核](evidence/EXP-INV-571-多幅度候选独立求解复核.md) | 73 个困难起点中有 5 个经 MPB 确认从闭隙变为开隙，两种自由选址在 16 对时均找到 5 个。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-572 分散选址的场响应代价](evidence/EXP-INV-572-分散选址的场响应代价.md) | 分散选址的场响应损失随交换量扩大，16 对时已超过固定点残差补偿 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-573 互补分组隔离同相接触](evidence/EXP-INV-573-互补分组隔离同相接触.md) | 四邻接触较多时，去料主要压低第四带，增料主要抬高第三带 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-574 交换加深后重闭隙的逐步定位](evidence/EXP-INV-574-交换加深后重闭隙的逐步定位.md) | 补入区内峰后两路第 8 至 16 对全部重叠，原先的重闭隙判断撤回 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-575 增去料分带响应的独立起点](evidence/EXP-INV-575-增去料分带响应的独立起点.md) | 新随机场初筛 97 个起点，全部通过几何去重 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-576 独立起点原样峰谷定位](evidence/EXP-INV-576-独立起点原样峰谷定位.md) | 97 个独立原样均闭隙，四个高对称点漏掉 39 个第三带峰 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-577 跨幅度共享峰谷的开隙复核](evidence/EXP-INV-577-跨幅度共享峰谷的开隙复核.md) | 共享峰谷后困难组可达起点由七个降为六个，最宽样本保留 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-578 增去料接触的独立分带检验](evidence/EXP-INV-578-增去料接触的独立分带检验.md) | 独立样本四项检验通过，增料接触抬高第三带、去料接触压低第四带 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-579 分增去料接触代价的设计检验](evidence/EXP-INV-579-分增去料接触代价的设计检验.md) | 分增去料设置接触代价没有改善全区设计，四组固定点均高估开隙数 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-580 分带接触效应的跨求解器检验](evidence/EXP-INV-580-分带接触效应的跨求解器检验.md) | 97 个起点的接触效应在 MPB 三档分辨率均复现，增料主要抬第三带，去料主要压第四带。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-581 开隙误判的共同峰谷归因](evidence/EXP-INV-581-开隙误判的共同峰谷归因.md) | 17 个起点上 56 次误判都由第三带峰造成，其中 45 次为峰值次序翻转。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-582 原样竞争峰预警回放](evidence/EXP-INV-582-原样竞争峰预警回放.md) | 原样预选一个分散高点识别 41 次误判，四点识别 47 次，八点直接取高值更好。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-583 竞争峰场的原样重建](evidence/EXP-INV-583-竞争峰场的原样重建.md) | 97 个起点的原峰谷场和频率完全复现，首个竞争位置与原峰的频差中位数为 0.001619。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-584 多峰共同约束的等面积设计](evidence/EXP-INV-584-多峰共同约束的等面积设计.md) | 五峰最小相对单峰平均增宽 0.000654，正宽从 24 增至 28，少于双峰的 29，整组未通过。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-585 单峰与五峰选址的全组独立复核](evidence/EXP-INV-585-单峰与五峰选址的全组独立复核.md) | 开发组 93 个共同有效起点上，五峰比单峰新增三个保守开隙，平均有符号带宽提高 0.000526。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-586 五峰设计的预留起点](evidence/EXP-INV-586-五峰设计的预留起点.md) | 131072 个新种子中 75 个通过竞争条件及几何去重，全部保留用于迁移检验。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-587 预留组原样峰谷定位](evidence/EXP-INV-587-预留组原样峰谷定位.md) | 预留组 75 个起点在加密采样下均为非正宽，四个高对称点漏掉 31 个更高的第三带峰。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-588 预留组的竞争位置与场响应](evidence/EXP-INV-588-预留组的竞争位置与场响应.md) | 预留组第一竞争点与原峰差值中位数 0.001259，五个起点已出现更高竞争点。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-589 五峰选址的预留组迁移](evidence/EXP-INV-589-五峰选址的预留组迁移.md) | 预留组正宽数单峰 18、五峰平均 23、双峰与五峰最小均 25，五峰相对双峰区间跨零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-590 多峰设计的局部形状学习消融](evidence/EXP-INV-590-多峰设计的局部形状学习消融.md) | 五峰局部形状修正新增两个正宽、丢失一个，平均带宽改善区间跨零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-591 预留组的局部形状学习消融](evidence/EXP-INV-591-预留组的局部形状学习消融.md) | 预留组五峰最小有无形状修正均为同样 25 个正宽，平均带宽增量区间跨零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-592 原样漏峰与设计增益分解](evidence/EXP-INV-592-原样漏峰与设计增益分解.md) | 五峰选址在两批中都减少了竞争点反超，预留组无原样漏峰的 70 例仍新增 5 个正宽。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-593 预留组四种选址的独立物理复核](evidence/EXP-INV-593-预留组四种选址的独立物理复核.md) | 预留组 MPB 共同有效 74 例，单峰保守新开隙 18 个，双峰与五峰各 24 个，未确认五峰优于双峰。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-594 分方向场响应的跨起点学习](evidence/EXP-INV-594-分方向场响应的跨起点学习.md) | 分方向场响应降低固定六点带宽误差，但竞争位置的相对频移误差没有稳定优于邻居计数。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-595 分方向响应学习指导五峰设计](evidence/EXP-INV-595-分方向响应学习指导五峰设计.md) | 分方向学习在 75 个已见起点上得到 26 个 FEM 正宽，相对原场和旧形状未证实平均增宽。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-20 | [EXP-INV-596 开发组峰谷位置的跨求解器回代](evidence/EXP-INV-596-开发组峰谷位置的跨求解器回代.md) | 48427 的正宽来自第三带漏峰，补入 MPB 峰谷坐标后 FEM 与 MPB 的带宽差降至 0.0000144。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-597 预留组峰谷位置的跨求解器回代](evidence/EXP-INV-597-预留组峰谷位置的跨求解器回代.md) | 预留组 300 个方案终点补入 MPB 峰谷坐标后 FEM 正负未变，仅平均方案一例与 MPB 名义异号。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-598 学习五峰新增候选交叉复核](evidence/EXP-INV-598-学习五峰新增候选交叉复核.md) | 两种学习方法新增的 FEM 候选均未通过 MPB 保守开隙判据。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-599 五峰设计残余损失的峰谷归因](evidence/EXP-INV-599-五峰设计残余损失的峰谷归因.md) | 两批形状五峰设计共有三个六点正宽在重搜后消失，均由附近第三带反超主导。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-600 两种学习选址的等面积组合干预](evidence/EXP-INV-600-两种学习选址的等面积组合干预.md) | 269260 原 427 点重搜出现 94 个正宽，602 补点后全部转负。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-601 最宽组合与单次换位的加密复核](evidence/EXP-INV-601-最宽组合与单次换位的加密复核.md) | 两个组合最宽者及各自最弱单步邻居均未通过 MPB 保守开闭翻转判据。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-602 内部竞争峰的共同网格复算](evidence/EXP-INV-602-内部竞争峰的共同网格复算.md) | 269260 补齐共同内部测点后，120 种组合全部负宽，撤回自适应重搜的 94 个名义正宽。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-603 补峰前后的位置效应与组合预测](evidence/EXP-INV-603-补峰前后的位置效应与组合预测.md) | 共同网格使 21 对换位中的同向对数由 4 增至 18，加性预测误差显著缩小。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-604 内部峰约束下的组合换位设计](evidence/EXP-INV-604-内部峰约束下的组合换位设计.md) | 269260 更换增去料位置后，256 种单次换位中 7 种在共同测点得到正宽。联合优化四步后预测宽度 0.000214。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-605 换位组合终点与最佳单步独立验证](evidence/EXP-INV-605-换位组合终点与最佳单步独立验证.md) | 原 MPB 协议仅单步 41 判正，611 补入内部峰后该判定不稳，联合四步未确认优于单步。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-606 两条换位路径的逐步全区检验](evidence/EXP-INV-606-两条换位路径的逐步全区检验.md) | 兼顾内部峰的四步组合在 192 FEM 全区重搜由负转正，宽度 0.000178，优于最佳单步。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-607 组合设计的分辨率与内部峰复核](evidence/EXP-INV-607-组合设计的分辨率与内部峰复核.md) | 269260 的联合终点在四档 FEM 局部复核中均为正宽，384 网格宽度为 0.000163。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-608 全边界单点响应组合选址](evidence/EXP-INV-608-全边界单点响应组合选址.md) | 全边界单点响应产生两峰联合七步和 X 单峰二十八步方案，冻结路径等待全区复核。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-609 全边界组合的逐步双侧重搜](evidence/EXP-INV-609-全边界组合的逐步双侧重搜.md) | 全边界联合七步得到 FEM 正宽 0.000489，同步 X 路为 −0.000856。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-610 全边界联合选址与同步单峰复核](evidence/EXP-INV-610-全边界联合选址与同步单峰复核.md) | 269260 联合七步按原 MPB 判据开隙，补入内部峰后仍为正宽，未确认优于更短的联合路径。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-611 双求解器竞争区域共同测量](evidence/EXP-INV-611-双求解器竞争区域共同测量.md) | 共同 203 点上，联合七步在 MPB 三档分辨率均正宽，同步 X 方案均为负宽。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-612 全边界换位的网格稳定性](evidence/EXP-INV-612-全边界换位的网格稳定性.md) | 全边界联合七步通过四档局部 FEM 判据，384 网格正宽 0.000477。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-613 同一撤回位置的两种替换对照](evidence/EXP-INV-613-同一撤回位置的两种替换对照.md) | 同一处撤回后，单峰选址使内部峰反升，联合选址同时压低内部峰并抬高谷。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-614 跨起点全边界响应选址](evidence/EXP-INV-614-跨起点全边界响应选址.md) | 74 个起点中 41 个因第二竞争点改变七步终点，另 33 个相同。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-615 跨起点联合换位重搜](evidence/EXP-INV-615-跨起点联合换位重搜.md) | 74 个起点的 FEM 正宽数依次为 25、22、29。41 个换位不同的起点上，联合带宽均高于单峰。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-616 跨起点联合换位独立复核](evidence/EXP-INV-616-跨起点联合换位独立复核.md) | MPB 复核 74 组均有效，起点、单峰和联合的保守正宽数分别为 24、21 和 29。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-617 三锚点方向能量复算](evidence/EXP-INV-617-三锚点方向能量复算.md) | 222 个锚点的频率与 614 一致，逐方向能量合计的最大归一化偏差小于 2.11×10⁻¹³。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-618 跨起点方向响应学习](evidence/EXP-INV-618-跨起点方向响应学习.md) | 方向能量降低单点频移误差，但在实算响应叠加复评中相对局部几何的优势尚未确认。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-619 学习换位的全区重搜](evidence/EXP-INV-619-学习换位的全区重搜.md) | 三种模型在同样的 29 个起点上得到正宽，方向法未确认优于几何法。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-620 六种路径交叉补峰](evidence/EXP-INV-620-六种路径交叉补峰.md) | 六种路径交叉补峰后正宽名单均未改变，方向法保留了逐点联合相对起点平均增宽的 86.2%。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-621 有限复算下的边界筛选](evidence/EXP-INV-621-有限复算下的边界筛选.md) | 每个起点预选 32 个位置再用实算单点响应配对，方向法通过三项叠加复评对照。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-622 有限复算终点的全区验证](evidence/EXP-INV-622-有限复算终点的全区验证.md) | 方向模型每组复算 32 个位置后，55 组复现全量联合终点，未稳定超过局部几何。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-623 有限复算三模型独立验证](evidence/EXP-INV-623-有限复算三模型独立验证.md) | 方向法在已见起点通过两项 MPB 对照，相对几何法多一个保守正宽。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-624 无训练物理筛选对照](evidence/EXP-INV-624-无训练物理筛选对照.md) | 方向模型比两种无训练规则更常复现全位置实算终点，叠加复评通过两项对照。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-625 无训练筛选的组合重搜](evidence/EXP-INV-625-无训练筛选的组合重搜.md) | 方向法的平均宽度超过两种无训练对照，但比逆介电常数规则少一个正宽终点。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-626 冻结方向筛选的新起点](evidence/EXP-INV-626-冻结方向筛选的新起点.md) | 冻结方向模型后，连续随机场中筛得 87 个去重新起点。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-627 新起点峰谷定位](evidence/EXP-INV-627-新起点峰谷定位.md) | 87 个新起点中，四点搜索漏掉 41 个更高的第三带峰。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-628 新起点竞争峰能量](evidence/EXP-INV-628-新起点竞争峰能量.md) | 补查 60 个位置后又发现 3 个更高的第三带峰。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-629 新起点五峰设计](evidence/EXP-INV-629-新起点五峰设计.md) | 五峰相对单峰多开四例，未确认优于双峰。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-630 无训练物理筛选独立验证](evidence/EXP-INV-630-无训练物理筛选独立验证.md) | MPB 下方向模型比两种无训练规则各多一例保守正宽。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-631 新母系三锚点能量](evidence/EXP-INV-631-新母系三锚点能量.md) | 五峰终点的 261 个锚点频率与选点时一致。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-632 新母系预选位置冻结](evidence/EXP-INV-632-新母系预选位置冻结.md) | 三个方法各预选 32 个位置，方向法与另两法平均共有约 27 和 28 个。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-633 新母系边界响应复算](evidence/EXP-INV-633-新母系边界响应复算.md) | 方向模型限额复算后有 65/87 个终点与全边界方法相同。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-634 新母系六组全区重搜](evidence/EXP-INV-634-新母系六组全区重搜.md) | 方向法相对五峰起点多开三例，未确认优于局部几何。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-635 新母系六组独立验算](evidence/EXP-INV-635-新母系六组独立验算.md) | 方向预选优于对数能量，未证实优于局部几何。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-636 新母系方向选址实测耗时](evidence/EXP-INV-636-新母系方向选址实测耗时.md) | 方向预选使选址及独立有限元验算合计耗时降低 25.31%。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-637 直边法向与切向响应](evidence/EXP-INV-637-直边法向与切向响应.md) | 冻结方向模型在新起点降低单位置频移误差，直边法向效应随增减料变号。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-638 同带直边方向复查](evidence/EXP-INV-638-同带直边方向复查.md) | 两组直边同带比较中，增料降频对法向分量更敏感，减料升频对切向分量更敏感。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-639 直边改动幅度干预](evidence/EXP-INV-639-直边改动幅度干预.md) | 直边两方向响应差在全幅显著大于微扰，增料早期未呈单调增强。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-640 直边幅度加密复核](evidence/EXP-INV-640-直边幅度加密复核.md) | 256 网格再次支持全幅大于微扰，效应大小随网格变化。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-641 竞争峰反超判断](evidence/EXP-INV-641-竞争峰反超判断.md) | 方向模型漏判较少，反超总错误的差异未排除零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-642 换位选址损失分解](evidence/EXP-INV-642-换位选址损失分解.md) | 311359 两侧带边都移出原锚点，三处响应叠加误差较小。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-643 七点拒绝退步换位](evidence/EXP-INV-643-七点拒绝退步换位.md) | 高对称点拦截两例退步，余下四例需要进一步定位。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-644 双网格补查竞争峰](evidence/EXP-INV-644-双网格补查竞争峰.md) | 双网格找回两例额外退步，但误弃一次有效改善。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-645 补峰决策独立求解复查](evidence/EXP-INV-645-补峰决策独立求解复查.md) | 双网格额外拦截两例，其中一例超过保守误差。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-646 退步换位子集归因](evidence/EXP-INV-646-退步换位子集归因.md) | 441348 七次换位在所有组合中均不利，311359 仍有 54 种子集改善。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-647 换位子集全区复查](evidence/EXP-INV-647-换位子集全区复查.md) | 六例所选子集均优于全换位，五例超过原样。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-648 起点终点交叉补峰](evidence/EXP-INV-648-起点终点交叉补峰.md) | 从终点峰谷出发回查起点及联合加密均未纠正误弃。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-649 最小带间距补查](evidence/EXP-INV-649-最小带间距补查.md) | 四种补点均未改变拒绝决定。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-650 次峰双带联合追踪](evidence/EXP-INV-650-次峰双带联合追踪.md) | 从偏离高对称点的高峰同时追踪两条带，六例退步全部拦截，误弃降为零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-651 双带追踪跨求解器复查](evidence/EXP-INV-651-双带追踪跨求解器复查.md) | 四轮追踪新增决定未在独立 MPB 中复现稳定收益。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-652 争议峰谷同点双求解](evidence/EXP-INV-652-争议峰谷同点双求解.md) | 固定 MPB 分辨率仅补入共同峰谷，332145 和 402834 的修改由改善转为退步。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-653 争议峰谷多起点加密](evidence/EXP-INV-653-争议峰谷多起点加密.md) | 六轮补查保留七例增量方向，336855 仍未通过带边移动判据。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-654 加密峰谷双求解复核](evidence/EXP-INV-654-加密峰谷双求解复核.md) | 共同位置加密后五组方向稳定，两组未通过联合判据。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-655 临界谷位细步复查](evidence/EXP-INV-655-临界谷位细步复查.md) | 336855 四组增量保持正值，最优位置触及外圈。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-656 子集收益同点验证](evidence/EXP-INV-656-子集收益同点验证.md) | 六个部分换位方案在共同测点均优于全换位，五个优于原样。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-657 临界谷位移心复查](evidence/EXP-INV-657-临界谷位移心复查.md) | 336855 移心后四组增量仍为正，最大带边变化小于三百万分之一。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-658 起点多峰换位组合](evidence/EXP-INV-658-起点多峰换位组合.md) | 87 组中多峰子集与全换位有 14 组不同，已锁定五组候选。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-659 换位组合全区开发比较](evidence/EXP-INV-659-换位组合全区开发比较.md) | 多峰子集相对全换位 11 胜 3 负，正宽由 34 增至 35，相对顺序前缀 9 胜 3 负。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-660 换位组合误差拆分](evidence/EXP-INV-660-换位组合误差拆分.md) | 子集相对原样的两次退步均由第三带漏峰引起，直接核算原有十二点仍会误判。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-661 子集分歧跨求解复核](evidence/EXP-INV-661-子集分歧跨求解复核.md) | 14 个分歧起点在共同位置上跨求解器复现子集对全换位 11 胜 3 负。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-662 多峰子集独立求解搜索](evidence/EXP-INV-662-多峰子集独立求解搜索.md) | 自由子集相对全换位有改善，相对前缀的差异均在误差和以内。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-663 原样精定位引导组合](evidence/EXP-INV-663-原样精定位引导组合.md) | 原样独自精定位峰谷后五组改变选择，两例已知退步均保留原决策。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-664 原样补峰选组全区验证](evidence/EXP-INV-664-原样补峰选组全区验证.md) | 原样补峰谷后 3 胜 2 负，正宽和退步数不变，未通过开发目标。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-665 离轴竞争峰独立选组](evidence/EXP-INV-665-离轴竞争峰独立选组.md) | 独立追踪竞争峰谷后 10 组改变选择，两次旧退步均改变换位组合。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-666 竞争峰选组全区验证](evidence/EXP-INV-666-竞争峰选组全区验证.md) | 按原定搜索同时补竞争峰谷减少一次退步，单补竞争峰六次改变均提高带宽，结果受测点限制。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-667 跨带窗口遗漏峰复核](evidence/EXP-INV-667-跨带窗口遗漏峰复核.md) | 三个原样均在共同补点发现更高第三带峰，441348 的 12 点子集相对原样从负转正。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-668 遗漏峰共同移心追踪](evidence/EXP-INV-668-遗漏峰共同移心追踪.md) | 441348 重新定位后 12 点子集相对原样仍为正，同时补峰谷改善更大，均未开隙。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-669 全组跨带补点审计](evidence/EXP-INV-669-全组跨带补点审计.md) | 统一补点后单补峰相对 12 点子集从六胜零负变为五胜一负，同时补峰谷七胜三负。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-670 移心峰谷双求解复核](evidence/EXP-INV-670-移心峰谷双求解复核.md) | 移心后四组计算均复现 441348 两种子集改善和全换位退步，仍未打开带隙。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-671 竞争峰选组独立求解](evidence/EXP-INV-671-竞争峰选组独立求解.md) | 补峰谷相对十二点均值略升，但胜负均未超过双方误差之和。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-672 竞争峰独立起点冻结](evidence/EXP-INV-672-竞争峰独立起点冻结.md) | 新批四点粗筛入选 123 组，去重保留 120 组，全部进入全区计算。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-673 独立窗口起点峰谷](evidence/EXP-INV-673-独立窗口起点峰谷.md) | 120 个临界起点中，四点检查漏掉 54 个第三带高峰，第四带未见对应遗漏。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-674 独立窗口起点场能](evidence/EXP-INV-674-独立窗口起点场能.md) | 附加测点在两个起点找到更高的第三带频率，均仍闭隙。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-675 独立窗口共同五峰设计](evidence/EXP-INV-675-独立窗口共同五峰设计.md) | 五峰最小在 120 组新起点开隙 38 组，比单峰多六组，三项带宽比较通过有限元判据。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-676 窗口共同起点方向场](evidence/EXP-INV-676-窗口共同起点方向场.md) | 120 个共同起点的 360 个锚点频率复算一致。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-677 窗口固定方向预选](evidence/EXP-INV-677-窗口固定方向预选.md) | 120 组方向预选名单已冻结，每组保留 32 个位置。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-678 窗口限额换位路径](evidence/EXP-INV-678-窗口限额换位路径.md) | 方向预选后复算 3840 个位置，得到 839 对等面积换位。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-679 独立窗口组合推荐](evidence/EXP-INV-679-独立窗口组合推荐.md) | 末轮双窗口相对十二点改变 13 组，相对等额首轮改变 11 组。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-680 独立窗口全区检验](evidence/EXP-INV-680-独立窗口全区检验.md) | 末轮窗口在两项比较中小幅改善平均带宽，三法均开隙 44 组。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-681 独立窗口跨求解器验证](evidence/EXP-INV-681-独立窗口跨求解器验证.md) | 末轮组合未增加保守开隙数，带宽微差与有限元方向相反。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-682 远处竞争峰逐点剔除](evidence/EXP-INV-682-远处竞争峰逐点剔除.md) | 保留新增峰让 574974 带宽增加 0.000612，517466 则小幅退步。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-683 五峰分歧补充验算](evidence/EXP-INV-683-五峰分歧补充验算.md) | 五峰新增六组中四组经 MPB 保守确认，一组误差界内，一组数值未决。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-684 五峰四臂跨求解器复核](evidence/EXP-INV-684-五峰四臂跨求解器复核.md) | 五峰取最不利值改善平均带宽，保守开隙数少于双峰。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-685 竞争峰差异位置互换](evidence/EXP-INV-685-竞争峰差异位置互换.md) | 574974 一对位置互换足以改变两个固定峰的次序，最大带宽增益出现在另一对。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-686 差异换位全区复查](evidence/EXP-INV-686-差异换位全区复查.md) | 574974 的第三带峰移至内部时，原来两个固定位置的频率顺序可以保持不变。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-687 双位置干预独立验算](evidence/EXP-INV-687-双位置干预独立验算.md) | 两个换位的 MPB 带宽均增加，未超过误差界，优劣与有限元相反。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-688 双位置干预带边分解](evidence/EXP-INV-688-双位置干预带边分解.md) | 单增介质触发峰位转移，两个撤销位置在组合后的带宽排序与单独撤销时相反。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-689 竞争峰收益来源分解](evidence/EXP-INV-689-竞争峰收益来源分解.md) | 五峰方案减少了第三带竞争峰造成的损失，新增开隙均来自原样四点未漏峰组。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-690 编辑前预判峰位接替](evidence/EXP-INV-690-编辑前预判峰位接替.md) | 局部几何校准降低两批编辑后远峰超出量的预测误差。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-691 四臂带宽排序校准](evidence/EXP-INV-691-四臂带宽排序校准.md) | 几何校准降低带宽误差，四臂重排未超过固定五峰最小。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-692 五峰选址去除几何校准](evidence/EXP-INV-692-五峰选址去除几何校准.md) | 未校准时五峰仍优于单峰，局部几何校准的额外收益未通过主比较。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-693 先叠加频谱再选带边](evidence/EXP-INV-693-先叠加频谱再选带边.md) | 逐点叠加频率恢复两种换位的排序，粗网格仍高估带宽。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-694 单对带宽相加对照锁定](evidence/EXP-INV-694-单对带宽相加对照锁定.md) | 两种叠加顺序在 120 组中有 16 组选址不同。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-695 两种叠加顺序的组合验算](evidence/EXP-INV-695-两种叠加顺序的组合验算.md) | 同样十四点下先叠加频率的设计在 16 个分歧组中 14 胜 2 负。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-696 校准选址收益分解](evidence/EXP-INV-696-校准选址收益分解.md) | 校准新增的两组开隙主要来自原峰谷改善，丢失的一组受第三带其他峰限制。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-697 未校准五峰独立验算](evidence/EXP-INV-697-未校准五峰独立验算.md) | 未校准五峰方案补算 117 个终点，114 个通过 MPB 数值检查。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-698 校准选址跨求解器比较](evidence/EXP-INV-698-校准选址跨求解器比较.md) | 局部几何校准未稳定改善独立开隙。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-699 叠加排序误差来源](evidence/EXP-INV-699-叠加排序误差来源.md) | 两次错误均发生在原十四点，密集搜索未改变十六组的优劣。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-700 带宽相加方案独立验算](evidence/EXP-INV-700-带宽相加方案独立验算.md) | 十个补充终点均通过数值检查，四个保守开隙。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-701 叠加顺序跨求解器比较](evidence/EXP-INV-701-叠加顺序跨求解器比较.md) | 逐点频率叠加在 MPB 下未复现新增开隙。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-702 换位之间的频率交互](evidence/EXP-INV-702-换位之间的频率交互.md) | 相邻换位的两两交互较大，全交互修正改变 58 组预测。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-703 定向生成开隙与调频缺口](evidence/EXP-INV-703-定向生成开隙与调频缺口.md) | 384 个定向生成起点中 114 个已开隙但未覆盖目标，123 个未开隙。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-704 定向生成起点峰谷复核](evidence/EXP-INV-704-定向生成起点峰谷复核.md) | 384 个起点加密后开隙和目标覆盖判定均不变。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-705 双位置换位共同峰谷复算](evidence/EXP-INV-705-双位置换位共同峰谷复算.md) | 共同测点上 574974 的排序随分辨率翻转。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-706 定向生成双带竞争场](evidence/EXP-INV-706-定向生成双带竞争场.md) | 384 个生成起点中第三带近竞争 15 例，第四带无近竞争例。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-707 定向生成改动响应与三任务锁定](evidence/EXP-INV-707-定向生成改动响应与三任务锁定.md) | 逐点叠加在三任务分别改变 51、22、38 个推荐。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-708 按距离截断交互的排序复核](evidence/EXP-INV-708-按距离截断交互的排序复核.md) | 相邻交互修正两例排序，更远交互降低预测误差却增加选择损失。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-709 近邻与全交互组合设计复核](evidence/EXP-INV-709-近邻与全交互组合设计复核.md) | 近邻交互和全部交互均改善有限元平均带宽，开隙集合不变。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-710 从局部几何预测换位交互](evidence/EXP-INV-710-从局部几何预测换位交互.md) | 联合局部几何和单次响应降低第四带交互误差，第三带变化很小。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-711 几何与单次频移的独立贡献](evidence/EXP-INV-711-几何与单次频移的独立贡献.md) | 局部几何有条件预测收益，联合模型相对零交互仍未通过。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-712 折外预测交互的设计验算](evidence/EXP-INV-712-折外预测交互的设计验算.md) | 联合模型在有限元中胜线性叠加，未胜去局部几何对照。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-713 生成晶胞三任务全区验算](evidence/EXP-INV-713-生成晶胞三任务全区验算.md) | 生成起点的逐点法通过扩隙与调频比较，指定频率扩隙未胜直接法。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-714 生成起点覆盖判定的跨求解器对照](evidence/EXP-INV-714-生成起点覆盖判定的跨求解器对照.md) | 四点和加密有限元均与历史已判的 376 例中 374 例一致。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-715 修改前的竞争间距与带边接替](evidence/EXP-INV-715-修改前的竞争间距与带边接替.md) | 第三带近竞争组换峰率为 27.22%，远组为 0.95%。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-716 生成晶胞局部校准的峰谷预判](evidence/EXP-INV-716-生成晶胞局部校准的峰谷预判.md) | 局部校准降低第三带接替幅度误差，第四带无接替。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-717 生成三任务的场能与几何预测](evidence/EXP-INV-717-生成三任务的场能与几何预测.md) | 几何校准在三任务分别改变 50、140、76 个推荐。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-718 生成三任务几何校准的增益检验](evidence/EXP-INV-718-生成三任务几何校准的增益检验.md) | 局部几何校准相对多峰谷原始场能通过三项有限元比较，精准调频达标从 48 增至 70。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-719 方向场与局部几何的跨来源检验](evidence/EXP-INV-719-方向场与局部几何的跨来源检验.md) | 匹配方向改善逐点频率预测，接替幅度优势未确认。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-720 末轮组合排序的分辨率敏感性](evidence/EXP-INV-720-末轮组合排序的分辨率敏感性.md) | 固定 MPB 极值坐标提高分辨率后，末轮带宽均差仍为负。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-721 组合分歧的共同坐标双求解器复核](evidence/EXP-INV-721-组合分歧的共同坐标双求解器复核.md) | 统一波矢坐标后 MPB 七项比较翻转，仍有跨求解器分歧。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-722 换位交互五法独立复算](evidence/EXP-INV-722-换位交互五法独立复算.md) | 独立 MPB 复算支持近邻交互、全部交互与联合模型相对线性基准的平均改善，未确认局部几何的独立增益。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-723 等面积换位与组合筛选的增益分解](evidence/EXP-INV-723-等面积换位与组合筛选的增益分解.md) | 五个新增保守开隙均来自等面积换位，组合筛选未再增加开隙。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-724 反例598133全子集带边分解](evidence/EXP-INV-724-反例598133全子集带边分解.md) | 598133 的七对换位中三对在全部背景下均有害，保留第 5、6 对在共同坐标上最佳。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-725 固定带边增益与竞争损失](evidence/EXP-INV-725-固定带边增益与竞争损失.md) | 两组固定位置改善但重选退步，598133 的损失来自第四带谷。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-726 全换位漏报的原峰与采样分解](evidence/EXP-INV-726-全换位漏报的原峰与采样分解.md) | 四次显著漏报均由 14 点未覆盖新的限制位置主导。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-727 生成三任务跨求解器统一验证](evidence/EXP-INV-727-生成三任务跨求解器统一验证.md) | MPB 独立复算支持几何校准的调频收益，扩隙和指定频率覆盖的额外收益未通过。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-728 原谱补测与远峰重选](evidence/EXP-INV-728-原谱补测与远峰重选.md) | 额外两点使超限从四组降至两组，强制分散未胜原谱排序。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-729 漏峰的原谱排名与位置漂移](evidence/EXP-INV-729-漏峰的原谱排名与位置漂移.md) | 四个漏峰位移约 0.008 至 0.009，补测池内新峰的原谱排名为 12 至 20。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-730 调频修改量与选址交叉锁定](evidence/EXP-INV-730-调频修改量与选址交叉锁定.md) | 调频推荐有 140 处分歧，其中 118 处改变了增减介质的组数。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-731 等量调频与位置校准实算](evidence/EXP-INV-731-等量调频与位置校准实算.md) | 384 个起点上，调频改善同时来自选址和修改量。逐位置校准对晶胞内平均的优势未通过。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-732 局部校准与方向平均的频移对照](evidence/EXP-INV-732-局部校准与方向平均的频移对照.md) | 同方向平均校准降低单次修改的频移误差，逐位置校准未显示额外优势。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-733 跨晶胞共享频移比例检验](evidence/EXP-INV-733-跨晶胞共享频移比例检验.md) | 跨晶胞共享一个比例即可降低大部分中心频移误差，当前晶胞信息仍有增益。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-734 共享频移比例的调频验证](evidence/EXP-INV-734-共享频移比例的调频验证.md) | 共享单比例将调频达标从 48 提高到 63，逐位置校准相对分方向比例优势未确认。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-735 边界接触与实算频移比例](evidence/EXP-INV-735-边界接触与实算频移比例.md) | 四像素组内共边和组外介质接触边数改善同来源留组频移预测。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-736 边界接触校准的组合调频](evidence/EXP-INV-736-边界接触校准的组合调频.md) | 接触模型调频达标 71 个，优于原始场能，尚未确认接触特征的独立增益。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-737 共边与空间距离对照](evidence/EXP-INV-737-共边与空间距离对照.md) | 控制像素距离及组外接触后，内部共边仍改善频移预测。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-738 跨目标共边与界面变化](evidence/EXP-INV-738-跨目标共边与界面变化.md) | 跨目标回放中分开计入内部共边和原界面接触优于只用界面变化。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-739 等界面修改的频移配对](evidence/EXP-INV-739-等界面修改的频移配对.md) | 同晶胞等界面配对中，共边较少的一侧平均有效频移比例更高。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-740 共边干预与非加性响应](evidence/EXP-INV-740-共边干预与非加性响应.md) | 固定三点后，第四点与其一共边时的有向非加性响应平均弱于远点，等界面匹配下仍成立。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-741 等界面选址的调频损失](evidence/EXP-INV-741-等界面选址的调频损失.md) | 等界面选择的排序改善尚未转化为稳定的调频误差下降。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-742 等界面调频机会与误选](evidence/EXP-INV-742-等界面调频机会与误选.md) | 界面模型与共边模型都找到了等界面候选中的全部调频达标机会。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-743 跨目标接触与组合共边调频](evidence/EXP-INV-743-跨目标接触与组合共边调频.md) | 共享系数相对原场能改善调频，加入组间共边后达标数最高，增益仍未通过对照。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-744 固定三点的跨目标选址](evidence/EXP-INV-744-固定三点的跨目标选址.md) | 共享斜率相对界面和原场能降低中心频移误差，并降低七选一的调频误差，达标数不变。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-745 新噪声定向生成与身份冻结](evidence/EXP-INV-745-新噪声定向生成与身份冻结.md) | 三个模型在新噪声下生成 384 个不同掩膜，均与 703 逐位不同。 | data_acceptance / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-746 新起点周期近重复隔离](evidence/EXP-INV-746-新起点周期近重复隔离.md) | 新批次与参考库无近重复，八组内部出现近重复，保留 56 个完整组共 336 个起点。 | data_acceptance / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-747 新噪声三任务预注册与原样复核](evidence/EXP-INV-747-新噪声三任务预注册与原样复核.md) | 336 个新起点全区核验有 212 个开隙，119 个覆盖目标。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-748 新起点竞争峰谷与原样场](evidence/EXP-INV-748-新起点竞争峰谷与原样场.md) | 新起点原样场通过核验，第三带次峰接近主峰的情况多于第四带次谷。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-749 新起点三任务推荐冻结](evidence/EXP-INV-749-新起点三任务推荐冻结.md) | 三种选址方法锁定 974 个不同改后掩膜。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-750 新起点三任务几何校准检验](evidence/EXP-INV-750-新起点三任务几何校准检验.md) | 新噪声六项比较仅校准扩隙通过。校准调频多达标 13 个，但少开隙 2 个。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-751 换位收益集中度与带边分解](evidence/EXP-INV-751-换位收益集中度与带边分解.md) | 全部交互法相对线性法有 53 例频宽上升，其中 49 例减少了换位数。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-752 固定换位数的交互选址复算](evidence/EXP-INV-752-固定换位数的交互选址复算.md) | 交互法推荐次数下换位选址改善，线性法推荐次数下未通过。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-753 相邻换位排斥与选址冻结](evidence/EXP-INV-753-相邻换位排斥与选址冻结.md) | 在交互法指定的换位次数下，优先减少共边使推荐一致数由 74 增至 93。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-754 相邻换位排斥的物理检验](evidence/EXP-INV-754-相邻换位排斥的物理检验.md) | 固定交互法推荐次数后减少共边提高平均有符号频宽，直接禁止共边的三种规则均未通过。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-755 双换位接触方向与带边误差](evidence/EXP-INV-755-双换位接触方向与带边误差.md) | 仅新增介质相邻时，线性叠加对频宽的高估比同起点无接触换位更大。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-756 四换位重配与上带边响应](evidence/EXP-INV-756-四换位重配与上带边响应.md) | 固定四次换位后，新增介质相邻的配对在 64 个起点中有 56 个频宽和更小。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-757 固定反向位置的四点配对干预](evidence/EXP-INV-757-固定反向位置的四点配对干预.md) | 固定反向位置后，两类相邻配对平均频宽差均为负。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-758 相邻换位方向场与配对预测](evidence/EXP-INV-758-相邻换位方向场与配对预测.md) | 方向场改善两个方向的第四带预测，频宽预测仅移除方向通过。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-759 双带方向场预测相邻损失](evidence/EXP-INV-759-双带方向场预测相邻损失.md) | 两带分开拟合后移除方向的频宽误差进一步下降，新增方向未通过。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-760 方向场校正双换位选址](evidence/EXP-INV-760-方向场校正双换位选址.md) | 方向校正降低双换位平均遗憾，仅相对场能总量通过预设比较。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-761 双接触修正与统一筛选对照](evidence/EXP-INV-761-双接触修正与统一筛选对照.md) | 双接触校正减小九例误差，筛选异向接触后与直接排除双接触的选址一致。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-762 跨来源相邻响应冻结预测](evidence/EXP-INV-762-跨来源相邻响应冻结预测.md) | 从等面积换位迁移到三点加一点，方向模型降低交互预测误差并改善三选一频宽。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-763 相邻方向系数的跨带检验](evidence/EXP-INV-763-相邻方向系数的跨带检验.md) | 相邻交互的两个方向系数异号，过零占比随能带和增减方向变化。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-764 方向阈值与跨来源频移检验](evidence/EXP-INV-764-方向阈值与跨来源频移检验.md) | 相邻交互频移的正负可由局部方向分量预测，四组平衡准确率为 89.05% 至 95.19%。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-765 双换位方向校正分歧复核](evidence/EXP-INV-765-双换位方向校正分歧复核.md) | 35 个共同有效分歧起点上，方向校正的平均有符号频宽高于三种对照，保守开隙数同为 12。 | physical_validation / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-766 固定几何的跨波矢方向干预](evidence/EXP-INV-766-固定几何的跨波矢方向干预.md) | 固定同一几何修改和带号，平行占比更高的波矢平均交互频移更高。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-767 原带边系数的非带边迁移](evidence/EXP-INV-767-原带边系数的非带边迁移.md) | 带边训练的方向模型在四组非主极值测点上均优于总量模型。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-768 逐波矢校正与双换位决策](evidence/EXP-INV-768-逐波矢校正与双换位决策.md) | 逐点方向校正降低候选频宽误差，120 次选址与原峰谷校正一致。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-769 定向生成相邻干预三任务](evidence/EXP-INV-769-定向生成相邻干预三任务.md) | 逐点方向修正相对线性改善三项平均得分，未超过原峰谷修正，各方法成功数相同。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-770 双换位三任务可达性](evidence/EXP-INV-770-双换位三任务可达性.md) | 120 个开发起点中，双换位能使开隙数从 36 增至 39，两个指定频率的调频和覆盖均无可达候选。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-771 新起点等量调频选择](evidence/EXP-INV-771-新起点等量调频选择.md) | 几何校准在 134 次调频改选中有 112 次改变增减数量。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-772 新起点调频收益拆解](evidence/EXP-INV-772-新起点调频收益拆解.md) | 只改选址达标 58 个，只改数量 52 个，两者一起调整达标 64 个，均未确立全面优势。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-773 跨目标场能比例与实算偏差](evidence/EXP-INV-773-跨目标场能比例与实算偏差.md) | 另一目标估计的单比例在两个方向均降低预测误差，按目标分别估计没有一致优势。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-774 共享比例新起点推荐](evidence/EXP-INV-774-共享比例新起点推荐.md) | 共享频移比例与逐位置校准在新组上有 112 次调频选择不同。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-775 共享比例新起点调频](evidence/EXP-INV-775-共享比例新起点调频.md) | 六项比较仅晶胞内平均相对于按方向和带号校准通过。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-776 调频达标跨求解器分歧](evidence/EXP-INV-776-调频达标跨求解器分歧.md) | 几何校准的 70 个有限元调频达标中 3 个未纳入共同有效集合，8 个未在 MPB 达标，另新增 3 个。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-777 原样求解偏差的调频迁移](evidence/EXP-INV-777-原样求解偏差的调频迁移.md) | 在两种调频选址的全部 372 个共同有效起点上，MPB 中心均低于有限元，原样偏差可部分预测编辑后偏差。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-778 跨求解器偏差修正与调频选择](evidence/EXP-INV-778-跨求解器偏差修正与调频选择.md) | 原样偏差修正提高既有终点的平均调频精度，未超过均值修正，三法均达标 75 个。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-779 方向交互三任务全区复算](evidence/EXP-INV-779-方向交互三任务全区复算.md) | 全区复算保留逐点方向相对线性叠加的三项收益，未优于仅在原峰谷加入方向修正。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-780 原样场方向选址锁定](evidence/EXP-INV-780-原样场方向选址锁定.md) | 已冻结 384 个原样的四组选择，方向项改变了部分选址。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-781 原样场方向选址检验](evidence/EXP-INV-781-原样场方向选址检验.md) | 仅用原样场时方向修正提高平均带宽与调频精度，未改善指定频率覆盖。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-782 新噪声方向选址冻结](evidence/EXP-INV-782-新噪声方向选址冻结.md) | 新噪声四臂七选一已锁定，方向项相对共享系数在三任务中改选 72、90、73 次。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-783 新噪声方向选址全区检验](evidence/EXP-INV-783-新噪声方向选址全区检验.md) | 方向交互在新噪声三任务九项比较中均改善平均得分，覆盖数与三种对照相同。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-784 覆盖误差分解与风险选址](evidence/EXP-INV-784-覆盖误差分解与风险选址.md) | 十点覆盖的三次可达失误中，按方案匹配历史残差改正两次，尚待新噪声检验。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-785 新噪声覆盖风险选择](evidence/EXP-INV-785-新噪声覆盖风险选择.md) | 按方案匹配历史误差后，相对方向点估计改变 20 次覆盖选择。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-786 覆盖风险全区迁移](evidence/EXP-INV-786-覆盖风险全区迁移.md) | 按方案匹配历史误差未改善新噪声覆盖，三项比较均未通过。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-787 覆盖风险跨网格复核](evidence/EXP-INV-787-覆盖风险跨网格复核.md) | 十点与全区的覆盖判断全部一致，按方案匹配历史残差保住两个临界案例。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-788 非嵌套峰位并集检验](evidence/EXP-INV-788-非嵌套峰位并集检验.md) | 合并原峰谷与全区结果后，三任务最优选择及九项比较结论均保持。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-789 风险改选的几何来源](evidence/EXP-INV-789-风险改选的几何来源.md) | 20 次风险改选中，选择相邻修改的次数从 1 增至 14。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-790 覆盖选址的单组影响](evidence/EXP-INV-790-覆盖选址的单组影响.md) | 6 次改选只获一条历史误差支持，其中 4 次对应开发晶胞 104。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-791 频移尺度与覆盖风险](evidence/EXP-INV-791-频移尺度与覆盖风险.md) | 按频移尺度换算残差后，只有单条历史误差支持的改选从 6 次减为 0 次。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-792 尺度校准新噪声检验](evidence/EXP-INV-792-尺度校准新噪声检验.md) | 尺度校准优于共享系数和按方案匹配，未超过方向点估计，覆盖概率误差改善未确认。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-793 调频欠调与过冲分解](evidence/EXP-INV-793-调频欠调与过冲分解.md) | 调频收益集中在改变修改数量的起点，主要表现为欠调减少。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-794 调频与开隙风险回放](evidence/EXP-INV-794-调频与开隙风险回放.md) | 预测带宽过小时回退到扩隙方案，两法开隙均达 249，但调频达标各少 2 和 4 个。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-795 局部校准与单比例直接比较](evidence/EXP-INV-795-局部校准与单比例直接比较.md) | 逐位置与单比例有 112 次选址差异，调频达标净差 1 个，未确认局部校准增益。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-796 相邻修改统一缩放对照](evidence/EXP-INV-796-相邻修改统一缩放对照.md) | 统一比例对照已在改后结果回传前锁定，三任务均有选址差异。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-797 相邻修改方向增益复核](evidence/EXP-INV-797-相邻修改方向增益复核.md) | 含方向和局部界面的模型优于原场能和两种统一比例，调频多达标一个。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-798 带边位置与频移误差分解](evidence/EXP-INV-798-带边位置与频移误差分解.md) | 39 和 154 的带边都留在原位置，后者的上下带边预测同时偏低。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-799 原界面方向与选址误差](evidence/EXP-INV-799-原界面方向与选址误差.md) | 原界面方向在四组带边误差比较中改善三组，九项选址比较均未通过。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-800 原命中保护与扩隙代价](evidence/EXP-INV-800-原命中保护与扩隙代价.md) | 原命中保护改选五次，保住 154 并保留 39 的扩隙，平均得分未超过方向法。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-801 临界修改单点否决](evidence/EXP-INV-801-临界修改单点否决.md) | 两批回放只需检查 11 个临界修改，较紧一侧拦下三次失效，另一侧未拦下。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-802 单点保护新噪声生成](evidence/EXP-INV-802-单点保护新噪声生成.md) | 64 组共 384 个新噪声晶胞逐位互异，与 745 无逐位重复。 | data_acceptance / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-803 单点保护起点隔离](evidence/EXP-INV-803-单点保护起点隔离.md) | 四例近重复导致四个整组移除，剩余 60 组 360 个起点。 | data_acceptance / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-804 临界保护新组原样全区验证](evidence/EXP-INV-804-临界保护新组原样全区验证.md) | 新组 360 个原样中 239 个开隙，115 个覆盖目标，10 个开隙且中心误差不超过 0.001。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-805 单点保护原场提取](evidence/EXP-INV-805-单点保护原场提取.md) | 360 个原样场通过核验，8 个起点的第三带前两处峰相距不超过 0.0005。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-806 新组方向与临界查询冻结](evidence/EXP-INV-806-新组方向与临界查询冻结.md) | 原命中中方向法和保护法无分歧，七选一不能检验临界否决。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-807 新组方向全区复算](evidence/EXP-INV-807-新组方向全区复算.md) | 七项可达的达标数四法均已达到，方向法相对总量提高三项平均得分。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-808 新噪声临界否决检验](evidence/EXP-INV-808-新噪声临界否决检验.md) | 原命中的方向推荐未触发保护，单点否决的额外效益未决。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-809 多位置方向选址冻结](evidence/EXP-INV-809-多位置方向选址冻结.md) | 扩至四十九选一后，三任务分别有 268、265、297 个起点选用新增位置。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-810 多位置方向设计复核](evidence/EXP-INV-810-多位置方向设计复核.md) | 四十九选一方向法三项得分对三个对照均通过，较同规模总量法各多一个达标。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-811 相邻与远点带边差迁移](evidence/EXP-INV-811-相邻与远点带边差迁移.md) | 方向修正改善七组频差误差、四组高低顺序，收益随带序与修改方式变化。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-812 临界候选单点检出](evidence/EXP-INV-812-临界候选单点检出.md) | 较紧一侧查到两个失效，但检出率差区间触零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-813 扩展候选保护方案补算](evidence/EXP-INV-813-扩展候选保护方案补算.md) | 两项补算的回退方案均覆盖目标，尚待与方向推荐比较。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-814 扩展候选临界保护复验](evidence/EXP-INV-814-扩展候选临界保护复验.md) | 三个分歧中单点检查均未改变推荐，未证明否决收益。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-815 方向与候选规模交叉复核](evidence/EXP-INV-815-方向与候选规模交叉复核.md) | 四十九选一时方向法的带宽和调频改善通过两种口径，覆盖得分的内缩区间跨零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-816 扩容推荐与七选一实算上限](evidence/EXP-INV-816-扩容推荐与七选一实算上限.md) | 扩容推荐超过原七项的实算上限，新增开隙两例、调准两例、覆盖三例。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-817 近远选址的频差损失](evidence/EXP-INV-817-近远选址的频差损失.md) | 两批增介质等接触第四带错序损失均减少超过 98%，该幅度限于局部二选一。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-818 第四带方向信息与线性校准](evidence/EXP-INV-818-第四带方向信息与线性校准.md) | 总量预测经线性校准后，方向法仍在两种增介质第四带对照上降低错序损失。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-819 随机锚点第四带选址验证](evidence/EXP-INV-819-随机锚点第四带选址验证.md) | 新锚点全区第四带排序准确率为 93.89% 和 88.06%，八项错序损失比较均通过。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-820 覆盖增益的单组影响](evidence/EXP-INV-820-覆盖增益的单组影响.md) | 125 号占相对总量法覆盖得分净增量的 88.9%，删去所在组后平均差仍为正。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-821 近远移除与第四带谷位置](evidence/EXP-INV-821-近远移除与第四带谷位置.md) | 125 号的近远移除都保留 M 点谷，方向模型判断对了频移顺序。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-822 移除响应的单点与共边分解](evidence/EXP-INV-822-移除响应的单点与共边分解.md) | 125 号的单点频差为负，共边交互使近点反超，360 个起点上的交互差预测也有改善。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-823 移除选址与单阈值对照](evidence/EXP-INV-823-移除选址与单阈值对照.md) | 325 个起点上方向法的错序损失为 1.13，低于总量法的 5.96 和单阈值的 26.06。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-824 跨求解器的达标分歧](evidence/EXP-INV-824-跨求解器的达标分歧.md) | 有限元新增的七例中，MPB 保留 252 号调准和 125 号覆盖，其他五个推荐未达标。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-825 分歧选址的带边响应迁移](evidence/EXP-INV-825-分歧选址的带边响应迁移.md) | 方向法在三任务六项带边频差误差比较中全部通过，删去 125 所在组后平均改善仍为正。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-826 临界回退的独立带边复核](evidence/EXP-INV-826-临界回退的独立带边复核.md) | 160 号备用方案内缩后仍覆盖 0.44，207 号备用方案的分辨率差超限。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-827 相邻交互能否纠正单点错序](evidence/EXP-INV-827-相邻交互能否纠正单点错序.md) | 单点判断错的 82 例均被实算二阶项纠正，同时新增 258 号一例错序。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-828 增介质新位置的相邻交互](evidence/EXP-INV-828-增介质新位置的相邻交互.md) | 增介质新位置上两种匹配的单点错序为 151 和 128 次，双点降至 1 和 2 次。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-829 相邻交互与全区第四带排序](evidence/EXP-INV-829-相邻交互与全区第四带排序.md) | 双点判断在两组全区对照中分别只错 1 和 2 次，原谷与全区排序没有反转。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-830 新锚点原场预测与双点实算](evidence/EXP-INV-830-新锚点原场预测与双点实算.md) | 新锚点上方向模型对两种匹配的原谷排序准确率为 93.89% 和 88.06%。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-831 小频差双点复算的全区检验](evidence/EXP-INV-831-小频差双点复算的全区检验.md) | 各补算 36 个小频差请求，等接触和等界面错序损失分别降低约 71% 和 45%。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-832 临界回退的覆盖与带宽取舍](evidence/EXP-INV-832-临界回退的覆盖与带宽取舍.md) | 160 号回退保住覆盖，280 号回退损失部分带宽，207 号回退仍未决。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-833 临界方案高分辨率对照](evidence/EXP-INV-833-临界方案高分辨率对照.md) | 提高分辨率后，160 和 207 两个方向推荐均失去目标，备用方案均保留覆盖。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-834 新锚点两侧带边与设计转化](evidence/EXP-INV-834-新锚点两侧带边与设计转化.md) | 两侧方向信息改善三个平均得分，四种方法各自的达标数完全相同。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-835 同锚点候选的达标机会](evidence/EXP-INV-835-同锚点候选的达标机会.md) | 同一新锚点的三种修改在 360 个起点上没有一次改变三任务达标状态。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-836 更换锚点与增减方向的达标机会](evidence/EXP-INV-836-更换锚点与增减方向的达标机会.md) | 新锚点未增加可达标起点，加入移除介质后可调准起点由 18 增至 28。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-837 同分保留与最大余量的覆盖差异](evidence/EXP-INV-837-同分保留与最大余量的覆盖差异.md) | 预测均未覆盖时改按余量选择，十项方向法恢复三个有限元命中，总量法恢复四个。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-838 四点与八点联合设计](evidence/EXP-INV-838-四点与八点联合设计.md) | 联合选择比四点方向法多调准 15 个起点，余量保护未通过覆盖得分判据。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-839 同数量四点与八点设计](evidence/EXP-INV-839-同数量四点与八点设计.md) | 方向法同数量八点比四点多调准 14 个，但少一个开隙，联合选择恢复开隙并多调准一个。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-840 四点八点与联合选择的独立复核](evidence/EXP-INV-840-四点八点与联合选择的独立复核.md) | MPB 中四八联合比四点多调准 11 例，内缩后少一个开隙，调频主比较未通过。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-841 调频步长与四点实测校正](evidence/EXP-INV-841-调频步长与四点实测校正.md) | 追加四点后 235 例中 217 例朝目标移动且未越过，校正没有多获得调准结构。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-842 高场分散修改的调频步长](evidence/EXP-INV-842-高场分散修改的调频步长.md) | 六档自由选址调准 83 个，固定路径调准 84 个，均比四八联合少保留带隙。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-843 追加调频的跨求解器检验](evidence/EXP-INV-843-追加调频的跨求解器检验.md) | MPB 在 231 个实际追加且前后开隙的案例上复现中心频移方向，四点实测校正无稳定额外收益。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-844 调频时的窄隙回退](evidence/EXP-INV-844-调频时的窄隙回退.md) | 预测窄隙时回退恢复九个带隙，六档重选仍调准 83 个，阈值由本批反例选定。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-845 多步长调频与回退的独立复核](evidence/EXP-INV-845-多步长调频与回退的独立复核.md) | 六档重选加回退把 MPB 调准数由 42 提高至 82，但内缩后开隙从 242 降到 240。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-846 调频带宽损失与相对回退](evidence/EXP-INV-846-调频带宽损失与相对回退.md) | 条件回退保留六档的 82 次调准，内缩开隙数从 240 恢复到 242。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-847 六档调频独立组生成](evidence/EXP-INV-847-六档调频独立组生成.md) | 生成 64 个新噪声组，384 个掩膜完全互异，与 802 无逐像素重复。 | data_acceptance / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-848 六档调频新组几何隔离](evidence/EXP-INV-848-六档调频新组几何隔离.md) | 隔离后保留 61 个完整组、366 个起点，达到 48 组门槛。 | data_acceptance / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-849 调频独立组原样全区验证](evidence/EXP-INV-849-调频独立组原样全区验证.md) | 366 个起点中 222 个开隙，111 个严格覆盖，四点和全区细化判定相同。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-850 调频独立组竞争场提取](evidence/EXP-INV-850-调频独立组竞争场提取.md) | 366 个起点中有 12 个第三带峰间距不超过 0.0005，第四带谷没有同等接近的竞争者。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-851 独立组三任务多步长推荐](evidence/EXP-INV-851-独立组三任务多步长推荐.md) | 366 个起点去重后共需复核 2346 个结构，六档方向和总量的调频选择有 135 处不同。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-852 独立组多步长与选址复核](evidence/EXP-INV-852-独立组多步长与选址复核.md) | 新组调频从短步的 46 个增至六档条件回退的 67 个，内缩后从 44 个增至 64 个。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-853 方向选址与实测频移差](evidence/EXP-INV-853-方向选址与实测频移差.md) | 同向同点数仅换一个位置时，方向法在 51 个共同开隙案例中有 45 个更接近目标，两法均调准 13 个。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-854 等界面位置响应跨步长验证](evidence/EXP-INV-854-等界面位置响应跨步长验证.md) | 增加介质时方向模型对近远位置频移差的误差约降四分之三，移除介质时未通过。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-855 首锚点等界面响应与步长](evidence/EXP-INV-855-首锚点等界面响应与步长.md) | 首锚点处，方向法降低四种位置频移差的平均绝对误差，但对跨步长变化未显示稳定优势。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-856 步长与带边竞争分解](evidence/EXP-INV-856-步长与带边竞争分解.md) | 共同网格重选对少数起点的跨步长位置响应影响突出，315 与 215 的第三带峰发生相反切换。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-857 位置效应叠加与极值顺序](evidence/EXP-INV-857-位置效应叠加与极值顺序.md) | 逐波矢叠加再取极值检出开发组五次第三带峰切换，增加介质的中点误差降低，移除未通过。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-858 叠加次序新组检验](evidence/EXP-INV-858-叠加次序新组检验.md) | 先逐波矢叠加再取峰谷，在增加介质时改善近位中点预测。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-859 原场预警第三带峰换位](evidence/EXP-INV-859-原场预警第三带峰换位.md) | 方向模型检出 42 次第三带换峰中的 36 次，较总量模型多检出一次。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-860 竞争峰换位的共边交互分解](evidence/EXP-INV-860-竞争峰换位的共边交互分解.md) | 204 号有两档换峰可由位置差解释，246 号两档交互判定未决。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-861 等候选下的场信息价值](evidence/EXP-INV-861-等候选下的场信息价值.md) | 方向信息改善新组的三项设计评分，岭回归增强未稳定超过原方向模型。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-862 竞争带边引导的逐点选址](evidence/EXP-INV-862-竞争带边引导的逐点选址.md) | 逐点跟踪竞争带边，在三项有限元任务中均优于总场选址和旧方法。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-863 同向同幅带边选址对照](evidence/EXP-INV-863-同向同幅带边选址对照.md) | 同方向同幅度时逐点选址多开隙 23 个、多调准 13 个、多覆盖 29 个。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-864 调频闭隙与场能量失衡](evidence/EXP-INV-864-调频闭隙与场能量失衡.md) | 38 条闭隙路径中 37 条固定原峰谷已闭合，另 1 条由共同网格换位转为闭隙。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-865 场能量失衡与闭隙独立检验](evidence/EXP-INV-865-场能量失衡与闭隙独立检验.md) | 新组 29 条闭隙路径均在固定原峰谷时闭合，原场能量差可预警其中 26 条。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-866 从闭隙预警到调频回退](evidence/EXP-INV-866-从闭隙预警到调频回退.md) | 247 个四点开隙起点中，原场能量差回退保回全部 12 个带隙，调准数仍为 50。相对中位数未通过。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-867 闭隙回退新组验证](evidence/EXP-INV-867-闭隙回退新组验证.md) | 固定路径上加入带宽判断保住 7 个带隙，未优于典型宽度变化。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-21 | [EXP-INV-868 跨位置调频带宽回退](evidence/EXP-INV-868-跨位置调频带宽回退.md) | 能量差回退在内缩口径下将开隙从 232 恢复至 242，调准仍为 82，未超越已有条件回退。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-869 跨位置回退新组复核](evidence/EXP-INV-869-跨位置回退新组复核.md) | 先实算短步再预警闭隙，未稳定优于已有条件回退。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-870 近邻交互临界换峰加密](evidence/EXP-INV-870-近邻交互临界换峰加密.md) | 246 号三档修改均可由单点位置差翻转 X 与 Γ 的排序，交互差放大了翻转。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-871 逐点选址三任务跨求解器复核](evidence/EXP-INV-871-逐点选址三任务跨求解器复核.md) | 逐点选址通过三任务九项 MPB 复核，内缩后同幅对照多开隙 26 个、多调准 18 个、多覆盖 27 个。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-872 同幅选址固定峰谷消融](evidence/EXP-INV-872-同幅选址固定峰谷消融.md) | 固定方向和改动量后，跟踪竞争峰谷改善连续评分，新增开隙为零。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-873 逐点选址盲验新组生成](evidence/EXP-INV-873-逐点选址盲验新组生成.md) | 三套冻结权重生成 64 组共 384 个新噪声起点。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-874 逐点选址盲验几何隔离](evidence/EXP-INV-874-逐点选址盲验几何隔离.md) | 几何隔离后保留 58 个完整组、348 个起点。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-875 局部介电调节与开隙阈值](evidence/EXP-INV-875-局部介电调节与开隙阈值.md) | 144 号逐点位置在局部介电常数 4.5 时闭隙、4.0 时开隙，同幅总场位置全程闭隙。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-876 逐点盲验原样全区计算](evidence/EXP-INV-876-逐点盲验原样全区计算.md) | 新组原样 348 个起点中有限元判定开隙 205 个，覆盖目标 117 个。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-877 逐点盲验竞争场提取](evidence/EXP-INV-877-逐点盲验竞争场提取.md) | 348 个原样的十处竞争场通过归一化及极值核对。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-878 逐点盲验旧方法锁定](evidence/EXP-INV-878-逐点盲验旧方法锁定.md) | 旧方法复现五组历史选择，在新组锁定 2269 个不同掩膜。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-879 逐点盲验三任务配对锁定](evidence/EXP-INV-879-逐点盲验三任务配对锁定.md) | 三任务锁定 2767 个不同修改掩膜，另保留 348 个原样。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-880 逐点三任务新组盲验](evidence/EXP-INV-880-逐点三任务新组盲验.md) | 同一生成器新噪声盲验九项比较通过，139 个明确闭隙起点中逐点法开隙 21 个，同幅总场开隙 2 个。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-881 带边残差学习与设计选择](evidence/EXP-INV-881-带边残差学习与设计选择.md) | 残差网络将第四带带边误差降低约一半，三项设计选择均未稳定胜过岭回归。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-882 闭隙起点的扩幅与残差提案](evidence/EXP-INV-882-闭隙起点的扩幅与残差提案.md) | 119 个闭隙起点新增 211 个待复算掩膜，网络与同池物理评分有 42 次不同选择。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-883 闭隙提案全区复核](evidence/EXP-INV-883-闭隙提案全区复核.md) | 119 个困难起点中，放宽到 48 格后有两例有限元开隙，神经残差未超过岭回归。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-884 固定波矢响应与极值转移损失](evidence/EXP-INV-884-固定波矢响应与极值转移损失.md) | 119 个困难起点的原逐点推荐中，仅 72 号出现固定原峰谷正宽而全区重搜闭隙。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-885 等面积加料与去料的方向判断](evidence/EXP-INV-885-等面积加料与去料的方向判断.md) | 原场能量差在 1464 对等面积加减料中选对相对带宽较大者 1405 次。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-886 连续边界等面积加减料](evidence/EXP-INV-886-连续边界等面积加减料.md) | 366 个原样中 56 个通过双向偏移几何筛查，全部能构造等面积连续加料和去料。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-22 | [EXP-INV-887 连续边界的三场景开隙验证](evidence/EXP-INV-887-连续边界的三场景开隙验证.md) | 整块改动使标称开隙从 35 增至 37，三场景共同开隙仍为 4 个。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-23 | [EXP-INV-890 PhysLaw-Diff 首轮端到端验证汇总（EXP-DAT-201、EXP-INV-888–892）](evidence/EXP-INV-890-PhysLaw-Diff首轮验证汇总.md) | 全九带对三波双谱相位律通过跨范式迁移与 P2/P3 物理门控，并在零频率标签 Gap-Only U-Net 与 4 个未见封存频率上实现真实 M9 MPB 显著提升。 | solver_replay / pilot | [completed](planning/带隙几何规律.md) |
| 2026-12-24 | [EXP-INV-890 PhysLaw-Diff 三种子全量、分级加密收敛与 WSL 正式验收](evidence/EXP-INV-890-PhysLaw-Diff三种子与分级收敛验证.md) | 在 8×RTX 5090 生成的 13,824 个候选上完成 M9 1,024 核 Tiered Refinement（r=64→128→160→192）与 WSL meep_env 独立验收（10/10 一致，max&#124;ΔW&#124;=2.98×10⁻⁸）。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-26 | [EXP-INV-895 PhysLaw-Diff 全域 TV、多波升级规律与跨骨干通用引导验证](evidence/EXP-INV-895-PhysLaw-Diff全域TV与跨骨干通用引导验证.md) | 在 3 个独立种子与 35,860 次新增真实 M9 TE MPB 求解及 WSL 独立验收下，PhysLaw-Diff + 周期 TV (G6) 在 50 步 ODE U-Net Flow Matching 上达 70.1% 原始命中率与 64.1% 合法命中率（反超 30 倍精调 CNN+TV 57.3%），在 12 个全域/封存任务上将合法命中率翻倍，并结合零 MPB 软拓扑重排达 100% Top-1/4/8 核心合法交付。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-25 | [EXP-INV-896 高阶多谷 Bloch-PWE 规律引导扩散与流匹配生成验证](evidence/EXP-INV-896-高阶多谷Bloch-PWE规律引导生成验证.md) | 在 3 个独立种子、31,521 次唯一 M9 全布里渊区 TE MPB 求解（含 70 例 r=128 加密）及本地 WSL 零误差复核下，零神经代理的子像素各向异性多谷 Bloch-PWE + 周期 TV 在 50 步 ODE U-Net Flow 上将高阶主任务（B4–B5、B7–B8、B8–B9）合法命中率从无引导 11.9% 与四波三谱 M2_HO_TRI+TV 的 20.5% 翻倍推至 42.4%（B7–B8 达 76.0%，封存未见频率达 44.1%），零在线 MPB 的 Best-of-64 重排实现高阶主任务 Top-1 100.0% 与未见频率 Top-4 批交付 100.0%。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-897 微缩平面波方向筛查](evidence/EXP-INV-897-微缩平面波方向筛查.md) | 13 波在四个带对中仅两个优于随机干预，81 波四个均优于随机。13 波每 64 个候选用时 1.96 秒，有效命中 20/64，HO-Tri 加末段孤点约束为 28/64。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-898 介电卷积逆与方向复验](evidence/EXP-INV-898-介电卷积逆与方向复验.md) | 29 波在新噪声下有三个带对优于随机单步干预。整程有效命中 50/128，CNN 为 58/128。每 64 个候选生成耗时中位数分别为 1.98 和 3.25 秒。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-899 同幅异相晶胞对](evidence/EXP-INV-899-同幅异相晶胞对.md) | 64 对等幅二值晶胞中，5 对在 9×9 网格上出现带隙开闭差异，其中 2 对在 15×15 加边界点后仍保留差异。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-900 引导窗口与基组消融](evidence/EXP-INV-900-引导窗口与基组消融.md) | 29 波早段八步有效命中 63/96，入选新噪声复验。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-901 独立查询与幅值基线冻结](evidence/EXP-INV-901-独立查询与幅值基线冻结.md) | 锁定八个相邻窗口查询、三个生成器和配对输入，尚未生成。 | data_acceptance / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-902 双先验等步长复验](evidence/EXP-INV-902-双先验等步长复验.md) | 早段八步下 29 波有效命中 61/128，低于 CNN 的 70 和 HO-Tri 的 69。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-903 带边偏差分解](evidence/EXP-INV-903-带边偏差分解.md) | 降低直接卷积权重改善二值带边，但灰度前向与截断误差方向相反。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-904 二值前向与介电权重](evidence/EXP-INV-904-二值前向与介电权重.md) | 二值前向与直接卷积权重 0.25 联用，有效命中从 61 增至 79，单独改动均下降。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-905 二值方向复验](evidence/EXP-INV-905-二值方向复验.md) | 两个分叉时点均有四个带对的正向平均余量高于正交随机方向。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-906 三先验旧任务比较](evidence/EXP-INV-906-三先验旧任务比较.md) | 29 波在八个旧主目标和四个迁移目标上的有效率分别比 CNN 高 8.92、10.29 个百分点。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-907 跨拓扑三波匹配](evidence/EXP-INV-907-跨拓扑三波匹配.md) | 功率距离、填充率和参照拓扑受控后，29 波组的三波关联在十二个旧目标上方向一致。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-908 八个冻结频率比较](evidence/EXP-INV-908-八个冻结频率比较.md) | 29 波在八个冻结查询上比 CNN 多命中 149 个有效解，单个有效解生成时间低 26.3%。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-909 冻结查询数值复核](evidence/EXP-INV-909-冻结查询数值复核.md) | 15×15 网格使随机组 5/64、临界组 8/64 的物理命中判定改变。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-910 三波关联迁移](evidence/EXP-INV-910-三波关联迁移.md) | 八个新查询中六个支持三波关联，B2–B3 两个频率出现反向结果。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-911 频率条件扩散迁移](evidence/EXP-INV-911-频率条件扩散迁移.md) | 频率条件 DDPM 上 29 波有效命中 260/768，CNN 为 256/768，差异未定。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-912 新查询波矢加密复验](evidence/EXP-INV-912-新查询波矢加密复验.md) | 半数噪声上的有效率优势从 7.29 降至 4.95 个百分点，加密区间跨零。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-913 新查询全量波矢复验](evidence/EXP-INV-913-新查询全量波矢复验.md) | 15×15 全量复验后 29 波的有效率比 CNN 高 7.49 个百分点，每批多 1.00 类有效拓扑。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-914 多波分裂与同幅对照](evidence/EXP-INV-914-多波分裂与同幅对照.md) | 29 波分裂曲线在八个新查询中的六个呈正向关联，随机同幅对的方向区间仍包含一半。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-915 独立同幅相位检验](evidence/EXP-INV-915-独立同幅相位检验.md) | 160 对独立同幅晶胞的方向正确率为 54.1%，95% 区间覆盖一半。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-916 同幅对的截断误差](evidence/EXP-INV-916-同幅对的截断误差.md) | 增加倒格基后裕量变化方向预测改善，113 波比 29 波高 7.66 个百分点，CPU 前向耗时约为其 25 倍。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-917 跨拓扑分裂截断复验](evidence/EXP-INV-917-跨拓扑分裂截断复验.md) | 113 波未提高物理引导组的平均跨拓扑分裂关联，CNN 组有所提高。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-918 等额复核与拓扑交付](evidence/EXP-INV-918-等额复核与拓扑交付.md) | 每批仅验 32 个候选时，拓扑分轮保留物理引导组平均 9.67 类，纯裕量排序交付更多有效解。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-919 旧查询等额复核](evidence/EXP-INV-919-旧查询等额复核.md) | 分轮复核在旧查询保留 32/36 批的全部有效类别，相比 CNN 的平均类别优势仍不确定。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-920 跨拓扑相位方向编辑](evidence/EXP-INV-920-跨拓扑相位方向编辑.md) | 相位切向正向编辑在 84/96 个晶胞上优于反向，37/48 对不同拓扑同时改善。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-921 相位编辑加密复验](evidence/EXP-INV-921-相位编辑加密复验.md) | 15×15 网格复核后，80/96 个晶胞和 34/48 对不同拓扑支持同一相位方向规则。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-922 未命中结构方向修复](evidence/EXP-INV-922-未命中结构方向修复.md) | 48 个近失起点中，相位编辑命中 30 个、完整梯度 40 个、随机编辑 9 个。另取 24 个闭隙起点，完整梯度开隙 13 个、命中 1 个。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-923 闭隙结构带边校正](evidence/EXP-INV-923-闭隙结构带边校正.md) | 最初闭隙的 24 个结构中，直接续修命中 9 个，带边校正后续修命中 12 个，差值区间跨零。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-924 免标签选点与编辑](evidence/EXP-INV-924-免标签选点与编辑.md) | 按预测挑选的临界结构经编辑从 58 增至 66 个命中，同等复核配额下直接选高分结构命中 89 个。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-925 低复核预算交付](evidence/EXP-INV-925-低复核预算交付.md) | 每批复核两个不同拓扑的高分候选，物理引导组在新查询 22/24 批、旧查询 32/36 批交付两类有效解。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-926 引导标注与交付成本](evidence/EXP-INV-926-引导标注与交付成本.md) | 29 波无需训练引导网络，复用时每个有效解节省 13.7% 求解核秒和 24.2% 生成卡秒。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-927 异拓扑带隙裕量迁移](evidence/EXP-INV-927-异拓扑带隙裕量迁移.md) | 跨引导器、先验和拓扑预测带隙裕量时，29 波两带曲线在八个目标的双向迁移中均优于完整功率谱。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-928 双带边跨目标迁移](evidence/EXP-INV-928-双带边跨目标迁移.md) | 跨目标时，双带边平均优于两带曲线；远频迁移主要受带隙中心偏移影响。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-929 固定带边偏差跨网格复验](evidence/EXP-INV-929-固定带边偏差跨网格复验.md) | 96 个已有晶胞的固定带边校正提高分类准确率，未改善加密网格的平均裕量误差。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-930 按已验拓扑分批复核](evidence/EXP-INV-930-按已验拓扑分批复核.md) | 按已验类别补缺可以降低每个有效结构的复核开销，但新目标的达标批次数未超过固定分轮。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-931 等量混合先验交付](evidence/EXP-INV-931-等量混合先验交付.md) | 循环混合先验在两面板各增加一个达标批次，按拓扑分配改善新目标覆盖但交付总数减少。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-932 第四带对高阶筛选](evidence/EXP-INV-932-第四带对高阶筛选.md) | 第四带对生成后追加 113 波筛选，物理生成组在两个面板各批均交付至少 16 个有效晶胞和 8 类拓扑。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-933 第四带对筛选基组缩减](evidence/EXP-INV-933-第四带对筛选基组缩减.md) | 49 波和 81 波筛选更快，但在两套第四带对任务上均未保留 113 波的达标数与有效数。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-934 第四带对跨生成池复查](evidence/EXP-INV-934-第四带对跨生成池复查.md) | 113 波在 DDPM 物理引导池找回 34/35 个有效解，三批仍未同时交付 16 个有效解与 8 类拓扑。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-935 求谱精度与编辑方向](evidence/EXP-INV-935-求谱精度与编辑方向.md) | 在按 29 波相位选出的正反编辑中，113 波完整梯度判对 85/96，仍需随机位移复查。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-936 随机编辑方向复查](evidence/EXP-INV-936-随机编辑方向复查.md) | 随机几何编辑上 113 波完整梯度的变化量误差较小，方向准确率优势未通过检验。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-937 独立复验条件冻结](evidence/EXP-INV-937-独立复验条件冻结.md) | 已冻结八个新频率、三组配对噪声和评价规则，历史回放通过，独立生成与物理求解尚未启动。 | data_acceptance / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-28 | [EXP-INV-938 八目标独立复验](evidence/EXP-INV-938-八目标独立复验.md) | 物理引导在八个留出频率的有效率高出 9.96 个百分点，每个有效解耗用的核秒与卡秒均下降，拓扑类数未退化的证据不足。 | solver_replay / completed | [completed](planning/带隙几何规律.md) |
| 2026-12-29 | [EXP-INV-943 现有冠军漂移分解、界面梯度保真度与三维 SOI 光锥诊断](evidence/EXP-INV-943-现有冠军漂移分解与三维SOI光锥诊断.md) | 115 组三场景二维 TE MPB、108 组配对边界翻转实算、20 组三维 220 nm SOI 光锥导模求解与 10 周期功率归一化 Meep 复核确认：EXP-INV-111 九带对冠军 0/9 通过硬 DRC，B4–B5 与 B5–B6 在 ±10 nm 刻蚀偏移下虽保持双方向周期贯通，仍因带边整体频移损失 43.9%–47.4% 带宽；双端点各向异性梯度正反配对符号一致率达 100%（18/18），但未经营标称水平集 Eikonal 链式回传时在 B4–B5 单步增益低于标称界面场；220 nm SOI 中 SiO2 底衬仅低频 B1–B3 圆孔存活，悬空硅膜下异形冠军在 B1–B4 存活（26.2% / 13.4% / 25.7%），而 B4–B5 无上限高频冠军全落入光锥、高填充圆孔仍保住 17.92% 导模带隙。 | physical_validation / completed | [completed](planning/极端带隙与制造鲁棒生成发现计划.md) |

</details>

<details markdown="1">
<summary>预检与参考（1 条）</summary>

| 审阅日期 | 实验与记录 | 摘要 |
|---|---|---|
| 2026-11-20 | [EXP-INV-024 远程训练环境预检](../results/inverse/EXP-INV-024-远程环境预检.md) | 参数化 DiT 在 N56 的 4090 分区完成 1 轮 GPU 预检，记录了设备、训练环境与提交方式。 |

</details>

<!-- evidence-index:end -->

环境与训练设施的检查单列在[运行环境与历史记录](evidence/README.md)。
