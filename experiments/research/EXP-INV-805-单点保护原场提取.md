# EXP-INV-805 单点保护原场提取

Draft · L3 · [配置](../../configs/research/exp_inv_805_probe_fields.yaml) · [路线](../../docs/inverse/planning/带隙几何规律.md)

对 804 全体原样按 748 的间隔和反演规则提取第三带五峰、第四带五谷，128 有限元重算梯度能量。核对极值频率、能量归一和身份。只用于推荐，无改后标签。M9 单作业 64 单线程进程，预计 3 核时，20 分钟上限 21.34 核时；804 核验通过后提交。WSL Ubuntu meep_env 验收，错误停止。
