---
title: EXP-FWD-037 正向组件双向置换
summary: 对同源训练的全谱代理逐组交换权重，检验指定带边监督带来的裕量变化能否定位到最终投影。
page_type: research_experiment
status: draft
audience: 正向代理与逆向设计研究者
owner: 正向模型负责人
last_reviewed: 2026-12-02
reading_time: 3 minutes
primary_layer: L3
---

# EXP-FWD-037 正向组件双向置换

对 K5 Binary 上同一紧凑 Global–Local 的两个监督目标，最终谱投影能否单独解释 B4–B5 / 0.57 的裕量误差变化？两端点来自同一轮数、同一初始化方案的 [EXP-FWD-034](EXP-FWD-034-指定带边损失试点.md)，分别用整谱 MSE 和增加权重 0.1 的带边 Smooth L1 从头训练。seed 0、子集和初始化程序相同，初始张量未单独存档。

1. **固定归属。** 将有状态的组件分为输入投影、两块中的 Tucker 谱卷积、两块中的周期局部卷积、块内归一化、空间池化前后的两次归一化、最终线性谱投影。每个状态键恰好归一组。两端点的归一化、模型参数、数据合同与权重指纹须通过核验。
2. **完整双向置换。** 对六组分别选择来自 MSE 或带边端点的权重，共 64 个模型。比较从 MSE 仅安装一组、从带边端点仅恢复同一组，以及其余组合上的差异。用所有替换次序的精确 Shapley 均值描述端点差；同时保留单组效应、反向撤回效应及双组偏离可加性的量。直接加载与各端点全组自交换、全组恢复的逐样本频谱输出须一致。
3. **固定病例与量纲。** 主池为原 K5 验证 1,000 行，辅助池为 EXP-DAT-199 已冻结的 256 个像素候选。两个池均有同 81 波矢、十带的真实频谱，DAT-199 部分晶胞有历史密核。计算物理频率下的两侧 MAE 和偏差、裕量 MAE、最紧边、正裕量混淆、前 64、B2–10 MRE。对正例还把上带边偏差分成“真实极小波矢处的频率偏差”和“在预测谱再取最小值的额外变化”，平分极值取波矢顺序中的第一项。按行保存结果。K5 的六个已知正例与该选择验证集曾被查看，独立母系/训练种子的确认另计。
4. **可推翻的判断。** 在 K5 上，若两端点裕量 MAE 的改善超过 0.0001，且只安装谱投影能实现至少一半改善、只撤回它也至少损失一半改善，支持“此对权重中读出承载主要改善”。任一方向未过门即未支持。分别报告外池以同门判断的结果。裕量 MAE 与前 64 名、绝对阈值的表现分列；按组差值不对应架构容量排名。若结果随组的背景或数据域反转，后续比较多种子的受限训练和成对交互，再修改相应组件。

`CUDA_DEVICE_ORDER=PCI_BUS_ID PYTHONPATH=src python -m phc2d.workflows.forward.branch_ablation.component_exchange --config configs/research/exp_fwd_037_component_exchange.yaml --output <新的运行目录> --device cuda:1` 在 WSL Ubuntu 的 `meep_env` 中重放既有权重和标签。[冻结配置](../../configs/research/exp_fwd_037_component_exchange.yaml)

## 新种子复验

完成 seed 0 的 64 组合后，针对域间方向变化冻结第二项检验。复用 EXP-FWD-035 基础组 seed 1、2 的带边终点，按照同一份训练配置、同一份 256 行 HDF5 视图、同一初始种子、相同验证选模规则，分别补训一个 MSE 端点。每种子只重放六个状态（两个完整端点、局部分支单装/撤回、谱投影单装/撤回）。K5 投影仍须两方向均解释至少一半且端点误差实质降低；DAT-199 投影两方向均增加误差、局部分支两方向均降低误差。每项必须在两个新增种子上各自满足，才称方向跨种子复现。其他量按种子照录。此协议是观察 seed 0 后形成的后续检验。[确认配置](../../configs/research/exp_fwd_037_component_confirmation.yaml)

在同一 WSL 环境运行 `CUDA_DEVICE_ORDER=PCI_BUS_ID PYTHONPATH=src python -m phc2d.workflows.forward.branch_ablation.component_confirmation --config configs/research/exp_fwd_037_component_confirmation.yaml --output <新的确认目录> --device cuda:1`。流程从归档配方生成仅改损失的 MSE 配方，复用同一原生训练入口，核对训练成员、优化步数、标准化器、验证选模与权重 SHA，再回放六个状态。
