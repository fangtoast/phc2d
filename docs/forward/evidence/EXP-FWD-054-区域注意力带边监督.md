---
title: EXP-FWD-054 区域注意力带边监督
summary: 带边监督改善总体误报，但重点带对保护条件未全部满足。
page_type: evidence
status: draft
audience: 正向预测与逆向设计研究者
owner: 正向模型负责人
last_reviewed: 2026-12-14
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-FWD-054
evidence_date: 2026-12-14
evidence_status: pilot
evidence_level: surrogate_held_out
dataset_scope: 全胞 K5 Binary，8000 训练晶胞，1000 开发晶胞，81 波矢，10 条 TE 能带
validation_backend: surrogate_only
evidence_scope: 种子 0 四组开发集配对比较
source_artifacts:
  - runs/20261214/EXP-FWD-054_202612141300/seed_0/A/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-054_202612141300/seed_0/B/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-054_202612141300/seed_0/C/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-054_202612141300/seed_0/D/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-054_202612141300/seed_0/A/strict_zero_cpu_diagnostic.json
  - runs/20261214/EXP-FWD-054_202612141300/results.json
  - runs/20261214/EXP-FWD-054_202612141300/metrics.json
  - runs/20261214/EXP-FWD-054_202612141300/pilot_original_final.sacct
  - runs/20261214/EXP-FWD-054_202612141300/pilot_recovery_final.sacct
  - runs/20261214/EXP-FWD-054_202612141300/seed_0/paired_diagnostics.json
  - runs/20261214/EXP-FWD-054_202612141300/seed_0/candidate_transitions.json
  - runs/20261214/EXP-FWD-054_202612141300/seed_0/translation_probe/manifest.json
  - runs/20261214/EXP-FWD-054_202612141300/seed_0/translation_probe/A.json
  - runs/20261214/EXP-FWD-054_202612141300/seed_0/translation_probe/B.json
  - runs/20261214/EXP-FWD-054_202612141300/seed_0/translation_probe/C.json
  - runs/20261214/EXP-FWD-054_202612141300/seed_0/translation_probe/D.json
  - runs/20261214/EXP-FWD-054_202612141300/seed_0/A/metrics.json
  - runs/20261214/EXP-FWD-054_202612141300/seed_0/B/metrics.json
  - runs/20261214/EXP-FWD-054_202612141300/seed_0/C/metrics.json
  - runs/20261214/EXP-FWD-054_202612141300/seed_0/D/metrics.json
---

# EXP-FWD-054 区域注意力带边监督

**两个带边监督组的总体漏判、误报均低于同期线性基线，但重点带对未全部达标，首轮无候选晋级。** C 的 B8–B9 误报超限，D 的 B9–B10 漏判超限；按[实验协议](../../../experiments/research/EXP-FWD-054-区域注意力带边监督.md)不扩种，保留原模型。以下均为单种子开发集探索，不代表独立母体或物理验收。

## 四组同期比较

各组训练 300 轮，按开发集 B2–B10 MRE 最低轮选权重。1,000 个开发晶胞包含 9,000 个相邻带对、253 个真隙，其中 99 个宽度为 (0, 0.005]。A 使用线性头和全谱 MSE；B 使用区域注意力头和 MSE；C、D 使用同一注意力头并分别加入 0.025、0.05 的带边监督。

| 组别 | 选中轮 | MRE | 漏判 / 误报 | 找回窄隙 |
|---|---:|---:|---:|---:|
| A，线性基线 | 278 | 0.5632% | 126 / 167 | 40 |
| B，区域注意力 | 298 | 0.5101% | 94 / 199 | 46 |
| C，注意力与带边 0.025 | 295 | 0.5106% | 111 / 156 | 40 |
| D，注意力与带边 0.05 | 294 | 0.5089% | 114 / 130 | 39 |

C、D 相对 A 分别少漏 15、12 个真隙，少误报 11、37 次。C 的 B8–B9 误报由 18 增至 29，D 的 B9–B10 漏判由 42 增至 47，均超过相应保护条件。C、D 分别找回 40、39 个窄隙，未超过 A 的 40 个。[四组结果](../../../runs/20261214/EXP-FWD-054_202612141300/metrics.json)

## 监督与误差取舍

同头比较中，C 相对 B 多漏 17 个、少误报 43 次；D 相对 B 多漏 20 个、少误报 69 次。整晶胞配对重采样 10,000 次的 95% 百分位区间分别为：C 的漏判 +1 至 +34、误报 −69 至 −17；D 的漏判 +4 至 +36、误报 −93 至 −45。带边项在本批数据上改变了漏判与误报的取舍；区间不能证明跨母体泛化。[配对诊断](../../../runs/20261214/EXP-FWD-054_202612141300/seed_0/paired_diagnostics.json)

D 相对 B 在 B9–B10 新增 16 个漏判、消除 4 个；新增中 13 个属于预测搜索后的闭合，3 个在真实极值位置已闭合。这是定位下一组对照的线索，不能单独证明误差机制。[逐例归因](../../../runs/20261214/EXP-FWD-054_202612141300/seed_0/candidate_transitions.json)

<a id="周期原点敏感性"></a>

## 周期原点敏感性

对开发集固定顺序前 128 个晶胞，将 r64 输入在两个周期轴上分别平移 1 像素，以及两轴各平移 4 像素；未平移和变换均使用同一 CPU 重载模型。按九个带对共 1,152 次严格零界判定，三种平移使 A 分别翻转 0、0、0 次，B 翻转 1、6、27 次，C 翻转 5、6、32 次，D 翻转 5、5、33 次。四像素平移时，B/C/D 的预测全谱平均绝对变化分别为 0.00129、0.00128、0.00128；A 约为 7.6×10⁻⁹。

周期输入平移对应同一周期材料的原点选择，但此处未重新运行 MPB；数字是同一开发集上的事后敏感性诊断，不能证明新母体上的频谱准确性或翻转方向更正确。结果表明固定区域读出的原点敏感性值得单独检验，不能据此断定它是 054 漏判的原因。[冻结诊断配置与结果](../../../runs/20261214/EXP-FWD-054_202612141300/seed_0/translation_probe/manifest.json)

## 执行与证据边界

N40 RTX 4090 同一软件环境运行；四组同骨干初值、B/C/D 同头初值及 300 轮随机流配对。原 C、D 作业第一轮出现 CUDA illegal memory access；实际训练样本同步诊断未复现，原因尚未确定。保留原失败记录，在排除原故障节点后分别恢复两组，均完成原定训练。预检、诊断、失败与四个完成作业合计约 5.876 GPU 小时，低于首轮 10 小时上限。[原作业账单](../../../runs/20261214/EXP-FWD-054_202612141300/pilot_original_final.sacct) · [恢复作业账单](../../../runs/20261214/EXP-FWD-054_202612141300/pilot_recovery_final.sacct)

WSL Ubuntu `meep_env` 禁用 GPU 重载四组权重，最大频率差为 1.79×10⁻⁷，低于 2×10⁻⁶。36,000 次判定中只有 A 的晶胞 6956、B7–B8 出现一次零界翻转：真实宽度 −0.000807，N40 预测为 0，CPU 重载为 5.96×10⁻⁸。主表使用归档 N40 预测，候选不晋级的判断不变。[零界记录](../../../runs/20261214/EXP-FWD-054_202612141300/seed_0/A/strict_zero_cpu_diagnostic.json)

原测试频谱、041 盲评母体和 044 数据未参与；单种子开发结果不足以认证独立母体、加密波矢或物理验证。
