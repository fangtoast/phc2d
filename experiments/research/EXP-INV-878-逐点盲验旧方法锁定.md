# EXP-INV-878 逐点盲验旧方法锁定

Draft · L3 · [配置](../../configs/research/exp_inv_878_blind_path_baseline.yaml) · [路线](../../docs/inverse/planning/带隙几何规律.md)

沿用 851 的旧方法和冻结系数。先在 805 原样上逐项复现历史决策，再对 877 的完整六元组推荐。48 至 64 组，6 档改动量，每档 48 个候选，另含原样。校验嵌套性、改动数、方向、组别和预测有限性。任一不符停止。仅锁定候选，不判断开隙。WSL Ubuntu meep_env 单线程限 30 分钟，保存 replay.csv、contrast.csv、choices.npz 和 metrics.json。
