# EXP-INV-798 带边位置与频移误差分解

Draft · L3 · [配置](../../configs/research/exp_inv_798_position_decomposition.yaml) · [路线](../../docs/inverse/planning/带隙几何规律.md)

复核 783 的 39 号增加方案一、154 号移除方案六及全部修改。按周期与反演等价匹配原第三带峰、第四带谷。记录实算极值相对原位置的优势，超过 1e−8 和 0.0001 分列，未采到原位置的留空。对方向预测统计上下边误差同号数、中心和半宽绝对误差。仅作事后诊断。

WSL Ubuntu meep_env 单线程复用存谱，限五分钟，无新增求解。来源摘要或结构身份不一致即停。输出 contrast.csv、metrics.json 和核验摘要。
