---
title: EXP-INV-020 条件扩散与 MPB 验证
summary: 最佳扩散候选在 r192 的有限 BZ 复核中覆盖 0.57，原 r64/96/128 分辨率门未通过。
page_type: evidence
status: draft
audience: 逆向设计研究者、实验执行者
owner: fangtoast
last_reviewed: 2026-11-17
reading_time: 6 minutes
primary_layer: L3
experiment_id: EXP-INV-020
planning_sync: completed
planning_ref: docs/inverse/planning/README.md
evidence_level: solver_replay
evidence_date: 2026-11-17
evidence_scope: 单种子、160 个硬像素几何、条件 DDPM 与小预算 MPB replay
dataset_scope: 参数邻域隔离 96/32/32
validation_backend: wsl_mpb
evidence_status: pilot
source_artifacts:
  - runs/20261117/EXP-INV-020_conditional_pilot_202611172000
---

<!--
  Conditional diffusion pilot and real MPB replay result.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-020 条件扩散与 MPB 验证

已核对[逆向规划中的对应事项](../../inverse/planning/README.md)。

条件 DDPM 从新几何的硬像素 MPB 正带隙样本学习频率条件，冻结的 16 个生成候选中 13 个在 81 点全 BZ 上覆盖 TE B4–B5 的 0.57。相同 MPB 粗筛次数下随机参数对照为 7/16；扩散从 64 个候选按多样性选择 16 个，随机组为 16 次独立抽样，候选池和筛选规则不同，此结果不构成公平算法优势结论。

## 数据与模型

160 个新结构为 Q01 局部层 80、Q01 宽层 40、圆孔和椭圆各 20，硬像素 MPB 160/160 成功。训练/验证/测试为 96/32/32；分别按 Q01 的 `s`、圆孔面积和椭圆角度隔离参数邻域。因目标区间内仅 16 种不同圆孔栅格，圆孔对照扩展为配置中 0.43–0.525 的分段范围。跨 split 周期平移及 D4 对齐最近 Hamming 分别为 val→train 0.00537、test→train 0.01758、test→val 0.00635，高于 0.005 预设下限。测试结构没有进入先验训练、目标构造或 checkpoint 选择。

模型只使用 70 个训练基础结构的正带隙及其 1,120 个平移视图，验证集有 26 个正带隙结构；训练 200 轮，验证最优噪声预测 MSE 为 0.00552。给定 0.57 的固定条件从真实正带隙中取样，同噪声下改变条件会改变输出，但该敏感性不是频率控制准确度证据。详见[配置](../../../configs/research/generative_inverse_conditional_pilot.yaml)和[模型记录](../../../runs/20261117/EXP-INV-020_conditional_pilot_202611172000/training/metrics.json)。

## 生成与物理复核

64 个候选全部通过二值和填充率检查、周期等价去重后仍为 64 个；候选到训练集周期/D4 对齐距离中位数 0.02185，1/64 小于 0.005，不能据此宣称强新颖性。生成结构存在孤立像素，最小特征尺寸与制造有效性尚未验收。

| 评价 | 条件 DDPM | 随机参数 |
|---|---:|---:|
| 冻结的 81 点 MPB 候选 | 16 | 16 |
| 81 点覆盖 0.57 | 13 | 7 |
| 选定的两例经 r64 密网格及局部加密仍覆盖 | 2 | 2 |
| 通过原 r64/96/128 数值门 | 0/2 | 0/2 |

最佳扩散候选 `candidate_0061` 在 r64 网格与局部加密上的带边为 0.563493–0.581133；采样误差约 0.00000006，r64→r96 上带边变化约 0.001001，超过 0.0005 门。r160、r192 的固定带边点最大变化约 0.000091；该补充不能改写原门未通过的事实。

[真实反向扩散轨迹](../../../runs/20261117/EXP-INV-020_conditional_pilot_202611172000/generated/diffusion_trajectory.png) · [训练曲线](../../../runs/20261117/EXP-INV-020_conditional_pilot_202611172000/generated/training_curve.png) · [16 个候选与 81 点 MPB](../../../runs/20261117/EXP-INV-020_conditional_pilot_202611172000/generated_report/mpb_candidate_gallery.png) · [最佳候选频谱](../../../runs/20261117/EXP-INV-020_conditional_pilot_202611172000/generated_report/best_coarse_spectrum.png) · [最佳候选细化](../../../runs/20261117/EXP-INV-020_conditional_pilot_202611172000/generated_refine_0/refinement.json)。

最佳生成候选的补充 r192 求解覆盖 25×25 全 BZ、边界及 r64 带边点，并在极值周围按 1/50、1/100 步长局部细化；带边为 **0.563853–0.582983**，归一化带隙约 **0.03336**，0.57 的最小裕量约 **0.00615**。r160→r192 固定带边点变化约 0.000091。这是生成结构在有限 BZ 采样与局部细化下的物理覆盖证据，不改变原 r64/96/128 门未通过的状态。

[高分辨率全 BZ 谱](../../../runs/20261117/EXP-INV-020_conditional_pilot_202611172000/generated_r192_fullbz/summary.json) · [r192 局部细化](../../../runs/20261117/EXP-INV-020_conditional_pilot_202611172000/generated_r192_local/summary.json) · [同噪声条件敏感性](../../../runs/20261117/EXP-INV-020_conditional_pilot_202611172000/generated/condition_sensitivity.json)。
