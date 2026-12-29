# EXP-INV-879 逐点盲验三任务配对锁定

Draft · L3 · [配置](../../configs/research/exp_inv_879_blind_path_pairs.yaml) · [路线](../../docs/inverse/planning/带隙几何规律.md)

在 874 保留的 58 组上只读原样场及 878 推荐。复用 862、863，先在旧组逐数组对照候选、预测和配对。开隙、调频、覆盖分别比较逐点法与总场、旧方法和同方向同幅总场。逐点每四次形成一个候选，最多 24 次，允许原样。检查全部索引、周期距离、改动面积和方向，失败即停止。仅锁定，不读取修改后频率。

WSL Ubuntu meep_env 每批单线程限 30 分钟。保存 choices.npz、matched.npz、contrast.csv、metrics.json 及核验摘要。
