# EXP-INV-790 覆盖选址的单组影响

Draft · L3 · [配置](../../configs/research/exp_inv_790_risk_influence.yaml) · [计划](../../docs/inverse/planning/带隙几何规律.md)

对 785 的全部 336 个覆盖推荐，按开发噪声组逐组删除历史误差，检查 64 次选择与完整风险选择的差异。对仅一条残差使推荐覆盖的改选，追溯开发样本和限制带边。同步记录按删组多数投票的选择，平票优先方向原推荐，其次最小编号。探索性敏感度分析，不能从删组稳定性推断物理收益。WSL Ubuntu meep_env 单线程五分钟，按完整剩余样本重算，复现 785，否则停止。输出 contrast.csv、metrics.json、choices.npz。禁止读取 783 标签。
