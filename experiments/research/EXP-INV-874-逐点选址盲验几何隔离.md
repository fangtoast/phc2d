# EXP-INV-874 逐点选址盲验几何隔离

Draft · L3 · [配置](../../configs/research/exp_inv_874_blind_path_isolate.yaml) · [路线](../../docs/inverse/planning/带隙几何规律.md)

复用 848 的全部历史库，再加入 847 的 384 个原样、852 与 871 的 MPB 结构、854、862、863、872 的有限元修改和 860 的分解结构。比较 873 的全部 384 个起点及批内前序，按周期平移、旋转与镜像后相差不超过 2% 像素的条件剔除整组六个起点。至少保留 48 组。WSL Ubuntu meep_env 四进程限 15 分钟，身份校验或旋转平移阳性检查失败停止。保存 pairs.json、references.csv、contrast.csv、targets.npz 和核验摘要。仅限所列参考库。
