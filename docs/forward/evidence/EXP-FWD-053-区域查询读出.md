---
title: EXP-FWD-053 区域查询读出
summary: 区域交叉注意力减少漏判，但误报与重点带对超限，首轮无候选通过。
page_type: evidence
status: draft
audience: 正向预测与逆向设计研究者
owner: 正向模型负责人
last_reviewed: 2026-12-14
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-FWD-053
evidence_date: 2026-12-14
evidence_status: pilot
evidence_level: surrogate_held_out
dataset_scope: 全胞 K5 Binary，8000 训练晶胞，1000 开发晶胞，81 波矢，10 条 TE 能带
validation_backend: surrogate_only
evidence_scope: 种子 0 四组开发集配对比较
source_artifacts:
  - runs/20261214/EXP-FWD-053_202612141040/seed_0/A/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-053_202612141040/seed_0/B/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-053_202612141040/seed_0/C/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-053_202612141040/seed_0/D/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-053_202612141040/seed_0/A/strict_zero_cpu_diagnostic.json
  - runs/20261214/EXP-FWD-053_202612141040/results.json
  - runs/20261214/EXP-FWD-053_202612141040/metrics.json
  - runs/20261214/EXP-FWD-053_202612141040/pilot.sacct
  - runs/20261214/EXP-FWD-053_202612141040/preflight/gpu_preflight.json
  - runs/20261214/EXP-FWD-053_202612141040/seed_0/false_positive_strata.json
  - runs/20261214/EXP-FWD-053_202612141040/seed_0/paired_diagnostics.json
  - runs/20261214/EXP-FWD-053_202612141040/seed_0/candidate_transitions.json
  - runs/20261214/EXP-FWD-053_202612141040/seed_0/A/metrics.json
  - runs/20261214/EXP-FWD-053_202612141040/seed_0/B/metrics.json
  - runs/20261214/EXP-FWD-053_202612141040/seed_0/C/metrics.json
  - runs/20261214/EXP-FWD-053_202612141040/seed_0/D/metrics.json
---

# EXP-FWD-053 区域查询读出

**区域交叉注意力减少漏判，但误报增加，未通过首轮。** 在 1,000 个开发晶胞上，D 相对同期线性基准 A 少漏 32 个真隙、多误报 32 次，三个重点带对的误报增量超过 3 次；C 的总体漏判、误报与 MRE 均变差。按[原协议](../../../experiments/research/EXP-FWD-053-区域查询读出.md)不扩种，保留原模型。

## 四组同期比较

各组训练 300 轮，按开发集 B2–B10 MRE 最低轮选权重。九带对共 9,000 项、253 个真隙，其中 99 个宽度在 (0, 0.005]。各组使用相同 Global–Local 骨干和全谱 MSE；B 查询共享向量，C 对池化前区域做 MLP 聚合，D 用波矢与带序查询区域。C/D 总参数均为 3,010,529。

| 组别 | 选中轮 | MRE | 漏判 / 误报 | 找回窄隙 |
|---|---:|---:|---:|---:|
| A，线性基准 | 278 | 0.5632% | 126 / 167 | 40 |
| B，共享向量坐标头 | 295 | 0.5348% | 117 / 177 | 39 |
| C，区域 MLP | 299 | 0.6712% | 143 / 206 | 28 |
| D，区域交叉注意力 | 298 | 0.5101% | 94 / 199 | 46 |

D 相对 A 的漏判和误报分别变化 −32、+32；按整晶胞配对重采样 10,000 次，95% 百分位区间分别为 −50 至 −14、+6 至 +58。D 相对 B 少漏 23 个，区间为 −39 至 −6，但多误报 22 次，区间为 −5 至 +49。D 相对 C 少漏 49 个，区间为 −67 至 −31，误报变化 −7，区间为 −37 至 +23。这些是单种子开发集探索性区间，不能认定跨母体泛化优势。[配对结果](../../../runs/20261214/EXP-FWD-053_202612141040/seed_0/paired_diagnostics.json)

## 重点带对与漏判

D 相对 A 在 B7–B8、B8–B9、B9–B10 分别多误报 16、12、8 次，均超过每对最多增加 3 次的保护门槛。D 的搜索后闭合漏判由 A 的 70 降至 47，真实极值位置已闭合的漏判由 56 降至 47。该拆分有助于设计进一步对照，不证明误报成因。[逐例归因](../../../runs/20261214/EXP-FWD-053_202612141040/seed_0/candidate_transitions.json)

相对 A，D 在 B7–B8 新增 27 个误报、消除 11 个，新增中 13 个的真实宽度位于 [−0.005, 0]；B8–B9 新增 19 个、消除 7 个，新增中 8 个位于该区间。B9–B10 新增 53 个、消除 45 个，其中仅 9 个新增误报的真实宽度位于该区间。误报并非都集中在真实零界附近。[误报分层](../../../runs/20261214/EXP-FWD-053_202612141040/seed_0/false_positive_strata.json)

## 覆盖、速度与证据边界

B4–B5 在目标频率 0.57 的开发集只有 6 个真实覆盖，A/B/C/D 分别找回 2/3/2/4 个、误报 3/3/0/1 个，样本不足以判断覆盖能力。N40 单晶胞推理延迟中位数分别为 6.71/6.70/8.75/8.89 毫秒，是本批记录。固定区域划分不保证任意单胞原点平移不变；本轮逐波矢归一仅支持本批 81 点，不能证明任意坐标的物理频率可信。

训练账单 5.349 GPU 小时，含 93 秒 GPU 预检合计约 5.375 小时，低于首轮 10 小时上限。四组同骨干初值和 300 轮随机流配对，C/D 共享区域编码初值在预检配对。WSL Ubuntu meep_env 禁用 GPU 重载四组权重，最大频率差 1.79×10⁻⁷，低于 2×10⁻⁶。36,000 次判定仅 A 一次零界翻转：晶胞 6956 的 B7–B8 真宽度为 −0.000807，N40 预测宽度为 0，CPU 重载为 5.96×10⁻⁸；严格零界下 CPU 多一次误报。主表沿用归档 N40 预测，候选不能晋级的判断不变。[零界记录](../../../runs/20261214/EXP-FWD-053_202612141040/seed_0/A/strict_zero_cpu_diagnostic.json)

原测试频谱、041 盲评母体和 044 数据未参与。单种子开发结果不足以认证独立母体、加密波矢或物理验证。
