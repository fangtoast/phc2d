# EXP-INV-877 逐点盲验竞争场提取

Draft · L3 · [配置](../../configs/research/exp_inv_877_blind_path_fields.yaml) · [路线](../../docs/inverse/planning/带隙几何规律.md)

876 成功后对全部保留起点按 805 的反演和最小距离规则提取第三带五峰、第四带五谷，128 有限元重算局部梯度能量。样本数由通过隔离的完整六元组决定。比较峰谷间距并检查能量归一、频率和结构身份。仅使用原样信息，后续按 873 固定方法推荐。

M9 单作业 64 单线程进程，预计 3 核时，限 20 分钟及 21.34 核时。WSL Ubuntu meep_env 验收，错误停止。保存 contrast.csv 和 metrics.json。
