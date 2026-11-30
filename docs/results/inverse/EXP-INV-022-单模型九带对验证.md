---
title: EXP-INV-022 单模型九带对验证
summary: 同一检查点经多批采样在九个指定带对各获得一个 MPB 通过样本，单次固定预算批次未达 9/9。
page_type: evidence
status: draft
audience: 逆向设计研究者、实验执行者
owner: fangtoast
last_reviewed: 2026-11-18
reading_time: 5 minutes
primary_layer: L3
experiment_id: EXP-INV-022
planning_sync: completed
planning_ref: docs/inverse/planning/README.md
evidence_level: solver_replay
evidence_date: 2026-11-18
evidence_scope: 单检查点、多批次搜索、九个冻结目标的本机 MPB 复核
dataset_scope: 周期去重与邻域隔离后的 17639 个晶胞
validation_backend: wsl_mpb
evidence_status: pilot
source_artifacts:
  - runs/20261117/EXP-INV-022_multiband_202611172130
---

<!--
  Multiband diffusion candidates and WSL MPB verification.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-022 单模型九带对验证

已核对[逆向规划中的对应事项](../../inverse/planning/README.md)。

**同一条件 Diffusion 检查点在九个相邻带对各生成了至少一个通过本机 MPB 复核的晶胞，其中 B4–B5 覆盖 0.57。** 这些成功样本来自多个独立采样批次；B7–B8 和 B9–B10 经过追加搜索，因此这不是单次每目标 64 个候选预算下的 9/9 成功率。统一新批次的固定预算检查需单独读取其运行结果。[结构与频谱图](../../../runs/20261117/EXP-INV-022_multiband_202611172130/figures/single_checkpoint_nine_bands.png)。

| 带对 | 冻结目标 a/λ | 下带边估计 | 上带边估计 |
|---|---:|---:|---:|
| B1–B2 | 0.299189 | 0.289113 | 0.307108 |
| B2–B3 | 0.424002 | 0.409463 | 0.436878 |
| B3–B4 | 0.493257 | 0.482072 | 0.501717 |
| B4–B5 | 0.570000 | 0.553944 | 0.573345 |
| B5–B6 | 0.653060 | 0.643592 | 0.669104 |
| B6–B7 | 0.686984 | 0.683113 | 0.698162 |
| B7–B8 | 0.562049 | 0.561369 | 0.563368 |
| B8–B9 | 0.815487 | 0.808347 | 0.836827 |
| B9–B10 | 0.808350 | 0.799914 | 0.819947 |

表中带边为在 resolution 128 的密网格和局部细化所找到的极值 k 点上，以 resolution 192 计算的估计，不代表对连续 BZ 在 resolution 192 的全局搜索。每个候选均使用 9×9、17×17、25×25、33×33 BZ 采样及局部细化，并比较 resolution 128、160、192；采样和分辨率变化各不超过 0.0005，目标余量大于两项变化之和。有限网格验证不是连续 BZ 带隙的数学证明。[冻结协议](../../../runs/20261117/EXP-INV-022_multiband_202611172130/protocol.json)。

所有成功候选的生成检查点 SHA-256 均为 `46b84cc00d1730b18e262281788dbb8f4ffb6e039a363f80c2ce64203c957cf5`。B1–B4 的复核保存在 [同检查点运行](../../../runs/20261117/EXP-INV-022_multiband_202611172130/same_checkpoint_eval/)，B4–B10 保存在 [本机交叉复核](../../../runs/20261117/EXP-INV-022_multiband_202611172130/cross_platform/)；后者先在 M9 预筛，再核对结构哈希并在 WSL `Ubuntu` 的 `meep_env` 复算。B7–B8 的带隙较窄，目标在最高分辨率估计下距下带边约 0.000681。

第一阶段无条件几何先验训练 35 轮，继承其权重后完成三轮各 200 轮的条件训练。后两轮增加固定目标附近正例的抽样比例，同时保留其他带隙频率采样；训练和验证按周期等价及邻域划分。首轮条件模型仅 3/9 带对通过，其失败和对照详见[首轮结果](EXP-INV-022-多带对首轮验证.md)。这一结果展示九个特定目标的可行性，不证明任意频率一定存在带隙或模型一定能找到解，也不构成多解成功率或公平预算方法比较。

为检验一次固定批次预算，另以随机种子 20261125 冻结每目标 64 个候选，并对每组最多 16 个进行粗筛、前两个高精度复核。该批次的 B7–B8 已完成且两个候选均未通过，因此这一批次不能达到 9/9；其余目标的测试仍受总体资源预算约束。[固定批次当前证据](../../../runs/20261117/EXP-INV-022_multiband_202611172130/fixed_batch_eval/partial_results.json)。

该固定批次随后达到 CPU 预算上限：B7–B8、B9–B10 未通过，B1–B2 有一个通过，B2–B3 有一个通过但第二候选在预算停止，其余带对未运行。原始 runner 的状态字段曾将这一提前停止写成 `evaluation_complete`；独立审计已更正为 `cpu_budget_exhausted`。[预算审计](../../../runs/20261117/EXP-INV-022_multiband_202611172130/fixed_batch_eval/audit.json)；[全局资源汇总](../../../runs/20261117/EXP-INV-022_multiband_202611172130/global_resource_summary.json)。

最终机器审计将这两种结论分开记录：[acceptance_audit.json](../../../runs/20261117/EXP-INV-022_multiband_202611172130/acceptance_audit.json)。
