---
title: EXP-FWD-044 等误报筛选
summary: 冻结 043 的四组预测器，独立校准每个带对的筛选门槛，再在另一组新晶胞上实测召回率与误报率。
page_type: research_experiment
status: draft
audience: 正向预测与逆向设计研究者
owner: 正向模型负责人
last_reviewed: 2026-12-13
reading_time: 4 minutes
primary_layer: L3
---

# EXP-FWD-044 等误报筛选

**在给定的误报预算下，开隙判定损失能否找回更多带隙？** [043 的四组比较](../../docs/forward/evidence/EXP-FWD-043-开隙判定监督.md)中，B 的漏判减少、误报增加，D 的总量改善但两个高阶带对越过保护值。按[重构计划](../../docs/forward/planning/正向模型重构计划.md#decision)，本轮只评估筛选用途。043 的严格零界结论、保护条件与停止扩种决定保持原样。

## 样本、预测器与真值

- [配置](../../configs/research/exp_fwd_044_calibration.yaml)冻结 043 种子 0 的 A、B、C、D 权重和来源哈希。A、C 是线性头与非线性头的全谱对照，B、D 分别附加开隙判定监督。全程不更新权重。对每批相同输入，用同一套 CPU、FP32 和批量 32 重载推理。
- 按原 K5 Binary 协议生成 1,024 个新晶胞，四个材料占比层各 256 个。仅按几何、样本标识和母种子排除与原 10,000 个晶胞、041 保留的 1,000 个独立评估母体以及新批内部的重复。盲侧仅参与程序化排重。r64 材料占比按 0.5 二值化，周期平移和正方形八种对称变换对齐后的像素差比例不超过 0.005 即停止。保留冲突证据，禁止按频谱或模型挑选新样本。
- HDF5 全部使用新验证数据标识。每层按样本编号 UTF-8 字节的 SHA-256 十六进制升序分半，前 128 个只用于校准，后 128 个只用于评价。冻结两份各 512 个晶胞的清单和哈希，再启动求解。原测试频谱与 041 盲评样本均不参与阈值选择或评价。
- 真值由 WSL Ubuntu 的 `meep_env` 运行 MPB，二维正方晶格 TE、介电常数 1/8.9、分辨率 64、mesh 3、全区 9×9 波矢和前十条频率升序能带，另取四条保护带。核对求解器版本、网格顺序、样本哈希和有限性。本轮只评价固定采样网格，不作连续布里渊区认证。

## 先校准，再评价

1. 每个带对的有符号宽度为上带最低频率减下带最高频率。真值和模型的物理判定均用宽度严格大于零。另以预测宽度作候选排序分数，在校准集按带对分别统计 A 以零界产生的误报数 $k$。A 在筛选中也保持零界。
2. 其余模型在该带对校准负例上的预测宽度从高到低排序，取第 $k+1$ 个分数作为筛选阈值，严格高于阈值才入选。零名额取最高分，全选取低于最小值的相邻浮点值。边界并列时保守少选，报告差额。无负例则停止该项比较。先写出所有阈值与校准误报数，才读取评价频谱。
3. 评价侧保留严格零界和固定阈值两套独立统计。报告九带对及微平均的分母、漏判、误报、召回率、精确率、实际误报率和宽度在 (0, 0.005] 的窄隙召回率。没有分母时不估计比例。单列 B8–B9 与 B9–B10，核对 B4–B5 对 0.57 的物理覆盖。筛选阈值不得用于改写能带、开隙或覆盖的物理定义。
4. 主要比较 B−A、D−C 和 D−A，补充 C−A。逐晶胞保留九对，以同一批晶胞配对重采样 10,000 次，报告漏判、误报和窄隙漏判差值的 95% 百分位区间。区间只描述固定阈值下评价样本的波动，不能代表跨种子效果。
5. 校准误报预算相同不保证独立评价误报率相同。若评价侧误报未增且召回增益有配对证据支持，记录筛选用途的候选优势，同时披露关键带对退化。若误报上升、并列导致预算不匹配或区间跨零，报告实际取舍和不确定性，不在评价集回调阈值。保留原模型，结合真实位置误差和搜索后收缩决定后续读出对照。

## 预算、停止与产物

以[既有粗网格求解中位数](../../runs/20261201/EXP-FWD-035_202612012223/external_dat199/cost/summary.json)每晶胞 12.47 秒作初估，1,024 个晶胞约需 3.55 核时，四核理想并行约 53 分钟。实际耗时以首批分片为准，另留几何排重、文件写入和四个预测器推理时间。仅限本地 WSL 的无训练核验，最多四个单线程求解进程、零 GPU、总墙钟 6 小时、24 核时，最多 1,024 个新晶胞。环境、身份、重叠检查、求解失败或越过资源上限即停止受影响步骤。只恢复通过校验的旧分片，不跳过失败样本。

在同一新运行目录 `$suite` 内依次执行下列步骤。启动前设置 `CUDA_VISIBLE_DEVICES=""`，限制 CPU 亲和性与截止时间，在 `resource.json` 记录配置原文的 `config_sha256`、资源上限与停止条件。分组通过后归档计划阶段的配置快照与摘要，在求解前将清单摘要写入独立锁文件。生成器负责求解分片、数据清单及求解记录。分析产物单独放在 `screening/` 下，逐模型保留预测和哈希，`thresholds.json` 固定校准结果，`metrics.json` 保存物理指标、筛选指标和配对差异。

~~~bash
cfg=configs/research/exp_fwd_044_calibration.yaml
phc2d data prepare-full-cell-plan --config "$cfg" --run-dir "$suite"
python -m phc2d.workflows.forward.band_diagnostics.calibration_roster --config "$cfg" --run-dir "$suite"
python - "$suite" "$cfg" <<'PY'
from hashlib import sha256
from pathlib import Path
import json, sys, time
root = Path(sys.argv[1])
path = root / "calibration_roster.json"
roles = json.loads(path.read_bytes())
assert roles["status"] == "passed" and not roles["deduplication"]["collisions"]
assert roles["config_sha256"] == sha256(Path(sys.argv[2]).read_bytes()).hexdigest()
assert roles["plan_sha256"] == sha256((root / "sample_plan.jsonl").read_bytes()).hexdigest()
with (root / "roster_lock.json").open("x") as dest:
    json.dump(dict(roster_sha256=sha256(path.read_bytes()).hexdigest(),
                   config_sha256=roles["config_sha256"], plan_sha256=roles["plan_sha256"],
                   locked_unix=int(time.time())), dest, indent=2)
PY
phc2d data generate --config "$cfg" --run-dir "$suite"
python -m phc2d.workflows.forward.band_diagnostics.screening --config "$cfg" --run-dir "$suite"
~~~
