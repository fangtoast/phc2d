---
title: 逆向设计结果
summary: 区分九带对特定目标的可行性、整批生成的调频响应，以及已有晶胞优化的物理结果。
page_type: landing
status: draft
audience: 光子晶体研究者与实验复现者
owner: 研究生维护，导师审阅科学判断
last_reviewed: 2026-11-30
reading_time: 2 minutes
primary_layer: L3
---

<!--
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 逆向设计结果


| 结论与条件 | 比较或验收门 | 决定与证据 |
|---|---|---|
| v51 的 U-Net 在 B3–B4 两个目标上显示跨三种子频率响应；B7 新批次的 2/6 个区间下界为正 | 同噪声的匹配输入相对交叉频率输入在 B3 的逐种子保守区间下界均为正 | 保留未判定范围并对照检索和变形；WSL 已独立复核四例密集带边 [B7 新批次](../results/inverse/EXP-INV-028-B7频率控制复验.md) · [首轮证据](../results/inverse/EXP-INV-027-U-Net首轮诊断.md) |
| 九个带对各至少一个晶胞通过加密 MPB 复核 | 固定预算批次中 B7–B8 和 B9–B10 未通过，部分任务预算耗尽 | 继续验证固定预算命中率 [九带对结果与预算审计](../results/inverse/EXP-INV-022-单模型九带对验证.md) |
| 物理反馈降低带边误差，五个独立来源的优化终点未命中 | 三个目标频率下各路线均未取得覆盖目标的名义或三场景共同带隙 | 继续评估反馈方法 [证据](../results/inverse/EXP-INV-016-独立来源与物理反馈结果.md) |

[回到规划](planning/README.md) · [按实验查证据](evidence/README.md)

<a id="inverse-evidence-index"></a>

## 按实验编号查结果

查 `EXP-INV-022` 时，先确认要核对哪一项：

| 要核对的结论 | 证据入口 |
|---|---|
| 同一检查点经多批采样后，九个带对各获得至少一个通过样本 | [多批累计结果](../results/inverse/EXP-INV-022-单模型九带对验证.md) |
| 单次固定预算批次的通过带对及停止原因 | [结果页的预算审计](../results/inverse/EXP-INV-022-单模型九带对验证.md) · [本地验收审计](../../runs/20261117/EXP-INV-022_multiband_202611172130/acceptance_audit.json) |
| 最早一轮冻结目标的通过情况 | [首轮采样](../results/inverse/EXP-INV-022-多带对首轮验证.md) |
| 加密采样如何改变单个开发晶胞的带边判定 | [带边校准](../results/inverse/EXP-INV-022-带边采样校准.md) |

<!-- evidence-index:start -->

<details markdown="1">
<summary>全部实验记录（33 条）</summary>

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
| 2026-12-05 | [EXP-INV-036 B8 纯噪声采样轨迹诊断](../results/inverse/EXP-INV-036-B8纯噪声采样轨迹.md) | 主组在 t=224 已有确认开隙样本，目标 0.80 仍落在隙外。三组 t=19 与终点掩膜逐张相同。 | solver_replay / completed | [completed](planning/README.md) |

</details>

<details markdown="1">
<summary>预检与参考（1 条）</summary>

| 审阅日期 | 实验与记录 | 摘要 |
|---|---|---|
| 2026-11-20 | [EXP-INV-024 远程训练环境预检](../results/inverse/EXP-INV-024-远程环境预检.md) | 参数化 DiT 在 N56 的 4090 分区完成 1 轮 GPU 预检，记录了设备、训练环境与提交方式。 |

</details>

<!-- evidence-index:end -->

环境与训练设施的检查单列在[运行环境与历史记录](evidence/README.md)。
