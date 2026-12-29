---
title: EXP-FWD-055 频域幅值读出
summary: 频域幅值读出减少误报，但漏判增加，两组候选均未晋级。
page_type: evidence
status: draft
audience: 正向预测与逆向设计研究者
owner: 正向模型负责人
last_reviewed: 2026-12-14
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-FWD-055
evidence_date: 2026-12-14
evidence_status: pilot
evidence_level: surrogate_held_out
dataset_scope: 全胞 K5 Binary，8000 训练晶胞，1000 开发晶胞，81 波矢，10 条 TE 能带
validation_backend: surrogate_only
evidence_scope: 种子 0 四组开发集配对比较
source_artifacts:
  - runs/20261214/EXP-FWD-055_202612142131/seed_0/translation_probe/manifest.json
  - runs/20261214/EXP-FWD-055_202612142131/seed_0/translation_probe/A.json
  - runs/20261214/EXP-FWD-055_202612142131/seed_0/translation_probe/B.json
  - runs/20261214/EXP-FWD-055_202612142131/seed_0/translation_probe/B_transitions.json
  - runs/20261214/EXP-FWD-055_202612142131/seed_0/translation_probe/C.json
  - runs/20261214/EXP-FWD-055_202612142131/seed_0/translation_probe/D.json
  - runs/20261214/EXP-FWD-055_202612142131/seed_0/translation_input_audit.json
  - runs/20261214/EXP-FWD-055_202612142131/seed_0/A/strict_zero_cpu_diagnostic.json
  - runs/20261214/EXP-FWD-055_202612142131/results.json
  - runs/20261214/EXP-FWD-055_202612142131/metrics.json
  - runs/20261214/EXP-FWD-055_202612142131/pilot.sacct
  - runs/20261214/EXP-FWD-055_202612142131/seed_0/paired_diagnostics.json
  - runs/20261214/EXP-FWD-055_202612142131/seed_0/A/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-055_202612142131/seed_0/B/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-055_202612142131/seed_0/C/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-055_202612142131/seed_0/D/wsl_cpu_replay.json
---

# EXP-FWD-055 频域幅值读出

**频域幅值读出减少了误报，也漏掉了更多真实带隙。** 相比同期线性基线 A，C 多漏 3 个，D 多漏 24 个。两组均未通过[首轮门槛](../../../experiments/research/EXP-FWD-055-频域幅值读出.md)，[控制器未启动复验](../../../runs/20261214/EXP-FWD-055_202612142131/results.json)。保留原模型和严格零界。

## 四组同期比较

K5 的 1,000 个开发晶胞共含 9,000 个带对，253 个真隙中有 99 个宽度在 (0, 0.005] 内。四组各训练 300 轮，按开发集 B2–B10 MRE 最低轮选权重。以下为单种子[开发集结果](../../../runs/20261214/EXP-FWD-055_202612142131/metrics.json)，尚无独立验证或 MPB 复算。

| 读出与监督 | MRE | 漏判 | 误报 | 窄隙找回 / 99 | 单晶胞延迟中位数 |
|---|---:|---:|---:|---:|---:|
| A 线性，MSE | 0.56315% | 126 | 167 | 40 | 6.55 ms |
| B 空间区域注意力，MSE | 0.51009% | 94 | 199 | 46 | 7.57 ms |
| C 频域幅值注意力，MSE | 0.55680% | 129 | 137 | 33 | 7.80 ms |
| D 同 C 加 0.05 带边监督 | 0.55291% | 150 | 121 | 24 | 9.02 ms |

## 哪项改动影响了带隙识别

B、C、D 的注意力头参数量和初值相同，四组骨干初值及 300 轮随机流配对。按整晶胞做 [10,000 次配对重采样](../../../runs/20261214/EXP-FWD-055_202612142131/seed_0/paired_diagnostics.json)，以下 95% 区间只反映本开发集的抽样波动。

- **C 相对 B** 更换区域表示后多漏 35 个（17 至 53），少误报 62 个（36 至 88）。窄隙多漏 13 个（2 至 24）。变化同时涉及频域变换、相位丢失和池化，无法单独归因于相位。
- **D 相对 C** 加带边监督后多漏 21 个（5 至 37），误报变化为 −16 个（−39 至 +7）。在真实带边位置已漏判的数量由 59 增至 80，搜索后新增漏判均为 70。仅调整极值搜索无法解释这次漏判数的增加。

## 运行与复核

N40 四张 RTX 4090 的[正式作业](../../../runs/20261214/EXP-FWD-055_202612142131/pilot.sacct)合计 19,784 GPU 秒。计入两次预检及[原提交](../../../runs/20261214/EXP-FWD-055_202612142010/pilot_cancelled.sacct)和[首次重试](../../../runs/20261214/EXP-FWD-055_202612142130/pilot_cancelled.sacct)的 189 GPU 秒，首轮共用 5.548 GPU 小时，低于 10 小时上限。追加排除 `g0768` 后四组完成训练，早先取消的具体原因仍未确认。

WSL Ubuntu 的 `meep_env` 以 CPU 重载四组权重，与 N40 归档预测的最大绝对差为 1.79×10⁻⁷，低于 2×10⁻⁶。36,000 次严格零界判定中仅 [A 的晶胞 6956、B7–B8](../../../runs/20261214/EXP-FWD-055_202612142131/seed_0/A/strict_zero_cpu_diagnostic.json)翻转。真实有符号宽度为 −0.000807，N40 预测为零，CPU 为 5.96×10⁻⁸。保留 N40 主表，晋级结论不变。

<a id="周期原点稳定性"></a>

## 周期原点稳定性

**频域组在三种平移下都保持了原有判定，但稳定性没有带来更高的带隙召回。** 按[预先固定的顺序与位移](../../../runs/20261214/EXP-FWD-055_202612142131/seed_0/translation_probe/manifest.json)，对前 128 个开发晶胞进行 CPU 推理。每列翻转次数均以同一权重未平移的 1,152 个带对判定为参照，MAE 表示平移前后预测频率的差异。

| 组别 | (1, 0) 翻转 | (0, 1) 翻转 | (4, 4) 翻转 | (4, 4) 全谱 MAE |
|---|---:|---:|---:|---:|
| A 线性 | 0 | 0 | 0 | 7.62×10⁻⁹ |
| B 空间区域 | 1 | 6 | 27 | 1.29×10⁻³ |
| C 频域幅值 | 0 | 0 | 0 | 9.25×10⁻⁹ |
| D 频域幅值加带边监督 | 0 | 0 | 0 | 8.83×10⁻⁹ |

这三种平移下 C、D 的最大频率变化均为 1.19×10⁻⁷。[对照原始标签逐对复核 B](../../../runs/20261214/EXP-FWD-055_202612142131/seed_0/translation_probe/B_transitions.json)后发现，(4, 4) 平移的 27 次翻转中，17 次纠正了原判定（5 个漏判、12 个误报），10 次引入了错误（2 个漏判、8 个误报）。另外两种平移分别使错误总数增加 1 个、减少 2 个。效果随位移而变，不能据此选定推理时的最佳原点。

[056 周期平移增强](../../../experiments/research/EXP-FWD-056-周期平移增强.md)保持 B 的空间读出和全谱 MSE，仅改变训练时随机平移的概率，分别检查原始输入的漏判、误报和同批平移翻转。

## 周期平移的输入核查

[输入核查](../../../runs/20261214/EXP-FWD-055_202612142131/seed_0/translation_input_audit.json)显示，8,000 个训练晶胞与 1,000 个开发晶胞之间没有排序后像素值完全相同的 64×64 面积分数网格。因此整数循环平移不会把训练输入变成完全相同的开发输入。该检查无法排除近似重复或同源结构。

前 64 个训练晶胞的 256×256 二值网格以 4×4 块取均值，精确恢复 64×64 面积分数。沿两轴各循环移动 4 个细像素再取均值，与在粗网格各移动 1 个像素一致。周期原点平移保留固定波矢的本征频率，后续增强只作用于训练输入。本次未用 MPB 重算平移后的频谱。
