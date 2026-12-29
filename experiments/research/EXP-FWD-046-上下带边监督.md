---
title: EXP-FWD-046 上下带边监督
summary: 在两个固定读出上分别监督采样带隙的上下边缘，与全谱 MSE 和仅监督有符号宽度的同期模型配对比较。
page_type: research_experiment
status: draft
audience: 正向预测与逆向设计研究者
owner: 正向模型负责人
last_reviewed: 2026-12-13
reading_time: 4 minutes
primary_layer: L3
---

# EXP-FWD-046 上下带边监督

**分别约束上下带边，能否找回窄隙且减少误报？** [045](../../docs/forward/evidence/EXP-FWD-045-全谱头容量对照.md) 中把线性头换成 256 维全谱头后，三个种子的窄隙在真实极值位置分别多漏 8、6、3 个。B9–B10 的真实位置漏判也连续增加。[042 的宽度监督](../../docs/forward/evidence/EXP-FWD-042-有符号宽度监督.md)只约束两条带边的差，两侧同向移动可保持宽度不变。本轮按[重构计划](../../docs/forward/planning/正向模型重构计划.md#loss)把[单带对的边缘监督](../../docs/results/forward/EXP-FWD-034-指定带边损失试点.md)推广到全部相邻带对。

## 同期对照

[训练配置](../../configs/research/exp_fwd_046_pair_edges.yaml)固定六层 Global–Local 骨干，每组从头训练。A、C 复现 045 中的两个读出，E、F 沿用 042 的损失。历史实验只用于解释动机。

| 全谱读出 | 只用标准化 MSE | 加上下带边项 | 加有符号宽度项 |
|---|---|---|---|
| 线性 | A，晋级基准 | B，候选 | E，宽度对照 |
| 256 维 GELU | C，读出对照 | D，候选 | F，宽度对照 |

模型仍只输出一张能谱。对带对 $n,n+1$，从预测谱和真谱分别反归一化，独立在 81 个波矢上求极值 $L_n=\max_k\omega_n(k)$、$U_n=\min_k\omega_{n+1}(k)$。令 $e_L=(\hat L_n-L_n)/s_n$，$e_U=(\hat U_n-U_n)/s_n$，$s_n$ 为训练集中相邻两带在所有波矢处的频率标准差均值。取 $\rho$ 为转折点为 1 的 Smooth L1。

$$
\mathcal L_{\mathrm{edge}}=\operatorname{mean}_{i,n}
\frac{\rho(e_{L,in})+\rho(e_{U,in})}{2},
\qquad
\mathcal L_{\mathrm{width}}=\operatorname{mean}_{i,n}\rho(e_{U,in}-e_{L,in}).
$$

[损失工厂](../../src/phc2d/forward/losses/sampled_edges.py)对 B、D 用全谱 MSE 加 $0.1\mathcal L_{\mathrm{edge}}$，对 E、F 用全谱 MSE 加 $0.1\mathcal L_{\mathrm{width}}$。保留负宽度。每个晶胞先对标签完整的带对平均，再对有有效带对的晶胞平均。缺标签时已知频点仍计入全谱项。极值并列时梯度平分。两项沿用同一系数，梯度尺度可不同，单次对比无法把差异完全归因于中心误差。

与 [041 的位置监督](../../docs/forward/evidence/EXP-FWD-041-输出头与联合监督.md)相比，本轮允许预测极值和真值极值出现在不同波矢。若预测在另一位置形成伪峰或伪谷，梯度会作用于该预测位置。真实位置仍可能闭合，须分开检查。

## 评价与停止条件

1. 沿用 K5 Binary 的 8,000 个训练晶胞和 1,000 个开发晶胞，二维正方晶格、TE、介电常数 1 和 8.9、r64、全区 9×9 波矢、十条升序能带。核验原数据、划分、波矢和 040 冻结参照的哈希，标准化只拟合训练集。原测试频谱、041 盲评母体和 044 两批数据不参与本轮。
2. 种子内配对骨干初值、同型头初值、批次顺序与逐轮随机流。FP32，AdamW，学习率 0.0005，批量 64，每组 300 轮、37,500 次更新。选 B2–B10 验证 MRE 最低轮，同分取最早。另报末两段各十轮均值相对变化、参数量、单晶胞延迟、批量吞吐和卡时。
3. 从归档谱按 $U-L>0$ 判定，报告九对各自和合计的漏判、误报、召回率、精确率、上下边缘及中心与宽度 MAE。开隙分层沿用 0.005、0.01、0.02 三个上界，闭隙单列 $[-0.005,0]$ 与更负区间。区分真实位置已漏与搜索后新增，追踪 B9–B10 的两侧收缩及 B4–B5 对 0.57 的覆盖和左右侧失误。六个目标覆盖正例仅供诊断。
4. 各种子分别报告 B−A、D−C、C−A、D−A、E−A、F−C、B−E、D−F 及交互 $(D-C)-(B-A)$、$(D-F)-(B-E)$。漏判、误报和窄隙漏判按完整晶胞重采样 10,000 次，九对一起抽取，报告差值的 95% 百分位区间。若同读出下相对全谱与宽度对照的收益未重复，不作带边监督稳定获益的结论。
5. [原晋级条件](../../docs/forward/planning/正向模型重构计划.md#decision)保持不变。候选相对同期 A 必须合计漏判、误报均严格下降，MRE 相对回退不超过 5%，B4–B5、B7–B8、B8–B9、B9–B10 各对漏判和误报分别最多增加 3 次。只在新候选 B 或 D 通过种子 0 后追加种子 1、2 的六组对照。同一候选在三个种子均通过才有资格进入独立母体验证。单列 MRE ≤0.5909%、微平均召回与精确率均 ≥75%、窄隙召回率 ≥60% 的工程目标。

## 资源与产物

按[045 首轮](../../runs/20261213/EXP-FWD-045_202612130954/pilot.sacct)和[复验账单](../../runs/20261213/EXP-FWD-045_202612130954/confirmation_retry1.sacct)估算，[N40 并行配置](../../configs/research/exp_fwd_046_paracloud.yaml)使用 RTX 4090、PyTorch 2.1.2+cu118，每项一卡六核。首轮六项预计 8–10 GPU 小时，最多 15。复验十二项预计再用 16–20 GPU 小时，最多 30。并发最多八卡，单项最多 150 分钟，预留末五分钟，十轮保存一次恢复点。非有限损失、数据与环境不符、配对失败或重载频率最大绝对差超过 $2\times10^{-6}$ 时停止受影响任务和扩种，核实回执和剩余预算后再处理。启动失败计入对应预算。

在独立部署目录使用[统一提交器](../../jobs/paracloud_submit_exp_fwd_041.py)和新的运行目录，排除已出现 CUDA 初始化失败的节点。保留提交与计费记录、源码版本、配置、权重、逐轮历史、随机流、验证频谱、逐对判定及配对结果。WSL Ubuntu 的 `meep_env` 禁用 GPU 复核预测和重载误差。

~~~bash
SBATCH_EXCLUDE=g0952,g0956 PYTHONPATH=src python -u jobs/paracloud_submit_exp_fwd_041.py "$suite" \
  --profile configs/research/exp_fwd_046_paracloud.yaml
~~~
