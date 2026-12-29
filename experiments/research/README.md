<!--
  Complete index of active phc2d research experiment profiles.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# Research Profiles

本目录描述研究实验的输入、非目标、执行入口和 gate，不承诺当前结果。公共实现进入 [`../../src/phc2d`](../../src/phc2d)，结果统一从 [`../../docs/results/README.md`](../../docs/results/README.md) 读取。

## 本轮补充协议

- [EXP-INV-939 现代神经代理公平基准](EXP-INV-939-现代强神经代理公平基准.md)、[EXP-INV-940 几何与跨带对泛化](EXP-INV-940-OOD几何与跨带对泛化.md)、[EXP-INV-941 B6–B7 高阶多谷逆向补齐](EXP-INV-941-B6B7高阶多谷逆向补齐.md)和 [EXP-INV-942 截断与几何正则消融](EXP-INV-942-截断与几何正则消融.md) 均为实验草案。
- [EXP-INV-944 A-P1 无扩散工艺约束三场景鲁棒拓扑优化基线](EXP-INV-944-无扩散工艺约束三场景鲁棒拓扑优化基线.md)：10 独立起点簇配对下，建立无扩散自由形态三场景鲁棒拓扑优化（AB-1）相对同算子预算单工况优化（AB-1-Nom）、p4m 对称鲁棒优化（AB-5-TO）与四族经典 0-DRC 参数模板（AB-0）的性能、漂移抑制率与 3D 220 nm SOI 光锥存活标尺。
- [EXP-INV-943 A-P0 现有冠军漂移分解与三维 SOI 光锥可行性诊断](EXP-INV-943-现有冠军漂移分解与三维SOI光锥可行性诊断.md)：Tier-EBL / Tier-Foundry 独立硬 DRC、EXP-INV-111 九带对冠军与经典几何 ±10 nm 刻蚀漂移分解、亚像素各向异性界面梯度保真度核验及 220 nm SOI（悬空硅膜 vs SiO2 底衬）3D 光锥导模与功率归一化 Meep 阻带诊断协议。
- [EXP-INV-896 高阶多谷 Bloch-PWE 规律引导生成验证](EXP-INV-896-高阶多谷Bloch-PWE规律引导生成验证.md)：三种子高阶多谷带对（`B4–B5`、`B7–B8`、`B8–B9`）主任务与封存未见频率（`0.62, 0.58, 0.78`）在线可微各向异性张量 Bloch-PWE + `STE` + 周期 TV 引导、零 MPB `Best-of-64` 重排及 `r=128` / WSL 正式验收。
- [EXP-PHY-010 各向异性张量 Bloch-PWE 与高阶多谷规律发现](EXP-PHY-010-各向异性张量Bloch-PWE与高阶多谷规律发现.md)：Li 因子化子像素各向异性逆介电张量、时间反演多谷光滑包络、圆盘截断标度与高阶二值边界翻转实算协议。
- [EXP-INV-895 PhysLaw-Diff 全域 TV 与跨骨干通用引导验证](EXP-INV-895-PhysLaw-Diff全域TV与跨骨干通用引导验证.md)：三种子扩展全域 12 任务 `G6`、公平 `CNN+TV`、跨架构/跨范式（U-Net DDPM / U-Net Flow / 50k 步 Patch-DiT / cVAE）即插即用、升级多波谱规律与应用端双层形态学清理复核。
- [EXP-PHY-009 多波 Bragg 微扰与环面能带拓扑机制验证](EXP-PHY-009-多波Bragg微扰与环面能带拓扑机制验证.md)：二阶 TE 多波耦合、可微软 Minkowski 环面拓扑、全布里渊区多谷竞争熵与对称切面 Wilson-loop Zak 相位机制验证。
- [EXP-INV-892 PhysLaw-Diff 未见频率与跨源泛化验收](EXP-INV-892-PhysLaw-Diff未见频率与跨源泛化验收.md)：四个封存预留频率零样本外推与跨源泛化协议。
- [EXP-INV-891 跨带对大尺度物理干预与场机制解释](EXP-INV-891-跨带对大尺度物理干预与场机制解释.md)：同功率谱大尺度相位反转干预与本征场介电能量集中度复核协议。
- [EXP-INV-890 PhysLaw-Diff 规律引导生成与消融](EXP-INV-890-PhysLaw-Diff规律引导生成与消融.md)：零频率标签与频率条件扩散模型的解析规律引导及消融协议。
- [EXP-INV-889 解析规律梯度方向与二值化保留门控](EXP-INV-889-解析规律梯度方向与二值化保留门控.md)：解析谱规律梯度方向一致性与连续到二值投影保留门控协议。
- [EXP-INV-888 跨带对几何物理规律发现与消融](EXP-INV-888-跨带对几何物理规律发现与消融.md)：九带对可微谱特征层级消融、母系隔离交叉验证与相位打乱空对照协议。
- [EXP-DAT-201 PhysLaw 多源数据审计与历史复现](EXP-DAT-201-PhysLaw多源数据审计与历史复现.md)：多源全胞数据周期 D4 去重、母系隔离与封存频率防泄漏审计协议。

- [EXP-INV-032 B4 纯噪声采样与母系增量](EXP-INV-032-B4纯噪声采样与母系增量.md)：分开检验后验均值采样和七个独立母系的短续训收益。

- [EXP-INV-031 B4 带隙重建诊断](EXP-INV-031-B4带隙重建诊断.md)：复用认证晶胞和原 U-Net 检查点，以低中噪声重建结果决定是否复验。

- [EXP-INV-030 B4 母系控制因子对照](EXP-INV-030-B4母系控制因子对照.md)：比较同母系定向补样和生成训练损失加权。

- [EXP-INV-029 B4 条件分配对照](EXP-INV-029-B4条件分配对照.md)：固定 v51 与 U-Net 的三种子条件重加权对照。

- [EXP-INV-028 B7频率控制复验](EXP-INV-028-B7频率控制复验.md)：三种子、新噪声的双频配对协议；权重核验、预算和远端执行待完成。

- [指定带边损失试点](EXP-FWD-034-指定带边损失试点.md)比较紧凑 Global–Local 在 K5 Binary 上的 B4–B5 带边、0.57 裕量和整谱精度。
- [等量混合分支消融](EXP-FWD-033-等量混合分支消融.md)：EXP-FWD-033，K5 与 K20 各 4k、Binary/Graded 分开；训练与测试待授权。
- [单域全局局部消融协议](EXP-FWD-032-单域全局局部消融.md)规定四域独立分支与容量对照。已完成的代理测试、未收敛的训练和证据入口见[分支消融结果](../../docs/results/forward/EXP-FWD-032-单域分支消融.md)。
- [官方算子与通道融合对比](EXP-FWD-031-官方算子与通道融合对比.md)：EXP-FWD-031，三模型四域三种子，从零训练；先完成双服务器 12 项准入，再释放 36 项正式训练。
- [同条件三seed收敛训练](EXP-FWD-026-收敛训练协议.md)：026/027保留300轮历史并热启动，028同条件从零训练，验证收敛与1000轮上限。

- [三核心模型与分支消融固定预算确认](EXP-FWD-024-三核心模型固定预算确认.md)：EXP-FWD-024/025，54项核心比较和30项分支重训。
- [单孔形状迁移测试](EXP-DAT-007-单孔形状迁移测试.md)：六族1200参数点，正式生成待求解准入。
- [PCSEL多晶格测试数据](EXP-DAT-008-PCSEL多晶格测试数据.md)：已确认十二族各2000点；M9求解、保留证据并交付N40。

## 数据与表征

- [EXP-DAT-200 带边代理回顾对照](EXP-DAT-200-带边代理回顾对照.md)在同一历史候选池比较两种主动学习骨干。

- [`full_cell_k5_dual_lane_xingyi.md`](full_cell_k5_dual_lane_xingyi.md)：EXP-DAT-005 K=5 binary/graded 各 10k 的 Xingyi 生成、审计与本地/N40 交付合同。
- [`EXP-DAT-006-K8-K10-K15配对数据生产.md`](EXP-DAT-006-K8-K10-K15配对数据生产.md)：K8/K10/K15 Binary/Graded 各 10k 的跨 K 配对、Xingyi 分 wave 生产与 WSL 验收合同。
- [`full_cell_dual_lane_data.md`](full_cell_dual_lane_data.md)：非 p4m 全胞双路线 real-MPB 数据协议。
- [`full_cell_graded_paracloud_m9.md`](full_cell_graded_paracloud_m9.md)：M9 渐变 10k 生成与 WSL 跨环境验收合同。
- [`full_cell_dual_lane_50000_xingyi.md`](full_cell_dual_lane_50000_xingyi.md)：Xingyi 二值/连续各 50k 的计划冻结、双节点提交、恢复与 WSL 验收合同。
- [`full_cell_resolution_convergence_xingyi.md`](full_cell_resolution_convergence_xingyi.md)：Xingyi 全胞 MPB 分辨率阶段 A 的 16 结构资源 pilot 与阶段 B 停止门。
- [`full_cell_dual_lane_sample_gallery.md`](full_cell_dual_lane_sample_gallery.md)：可追溯样本图册。
- [`representation_ablation.md`](representation_ablation.md)：输入表示消融。
- [`inverse_scale_preflight.md`](inverse_scale_preflight.md)：扩容前的资源、数据与 gate 预检。

## Forward、Query 与 Field

- [EXP-FWD-008-K5固定200轮训练与六域验证](EXP-FWD-008-K5固定200轮训练与六域验证.md)：历史冻结协议，当前状态以对应结果页为准。
- [EXP-FWD-009-K5权重热启动收敛续训](EXP-FWD-009-K5权重热启动收敛续训.md)：历史冻结协议，当前状态以对应结果页为准。
- [EXP-FWD-010-Joint各4k公平训练与六域验证](EXP-FWD-010-Joint各4k公平训练与六域验证.md)：历史冻结协议，当前状态以对应结果页为准。
- [EXP-FWD-011-Joint各4k续训至300轮](EXP-FWD-011-Joint各4k续训至300轮.md)：历史冻结协议，当前状态以对应结果页为准。
- [EXP-FWD-012-工作频率先验覆盖审计](EXP-FWD-012-工作频率先验覆盖审计.md)：历史冻结协议，当前状态以对应结果页为准。

- [`a1_fair_forward_query.md`](a1_fair_forward_query.md)：A1 Full-Wh / Query 公平对照。
- [`full_cell_k20_forward_seed0.md`](full_cell_k20_forward_seed0.md)：K=20 B/G 单 seed 正向训练、34-cell native/cross-lane 评估与 N40 分波提交合同。
- [`EXP-FWD-007-K5训练与六域验证.md`](EXP-FWD-007-K5训练与六域验证.md)：K5 全模型训练、K5/K20/F50 六域 510-cell 评估与 N40 授权门。
- [`EXP-FWD-014-gap决策损失短预算筛选.md`](EXP-FWD-014-gap决策损失短预算筛选.md)：公平 K5 4k+4k 的 baseline/gap-aware seed0、20 epoch N40 配对筛选；只读 validation，不访问 test。
- [`EXP-FWD-015-gap决策近简并审计.md`](EXP-FWD-015-gap决策近简并审计.md)：复用 EXP-FWD-014 冻结检查点，区分近简并评价效应与模型决策能力。
- [`EXP-FWD-016-gap排序与完整带隙短预算筛选.md`](EXP-FWD-016-gap排序与完整带隙短预算筛选.md)：一个待授权的 N40 ranked-v2 seed0 短筛任务；通过前不进入多 seed 或 test。
- [`EXP-FWD-018-K5理论频率加权全谱训练.md`](EXP-FWD-018-K5理论频率加权全谱训练.md)：已登记但不属于本次授权范围的 K5 理论频率加权配对训练合同。
- [`EXP-FWD-019-FNO-TFNO-ConvNeXt组件归因.md`](EXP-FWD-019-FNO-TFNO-ConvNeXt组件归因.md)：已授权的 F50 validation-only 冻结诊断、组件删除 seed0 漏斗、三 seed 配对确认与六域冻结评估合同。
- [`EXP-FWD-020-全局局部带隙算子桥接.md`](EXP-FWD-020-全局局部带隙算子桥接.md)：由 EXP-FWD-019 推导的固定融合频谱—周期大核桥接模型；G3 六域评估完成，G2 未通过，结果保持探索性 surrogate 边界。
- [`EXP-FWD-021-8k公平多域训练与六域验证.md`](EXP-FWD-021-8k公平多域训练与六域验证.md)：九个标准 Full-Wh 模型、七种固定 8k 多域制度、seed0 训练与六域 378-cell 探索性评估合同。
- [`EXP-FWD-023-固定模型十二域交叉测试.md`](EXP-FWD-023-固定模型十二域交叉测试.md)：复用 63 个冻结 checkpoint，在 N56 补充 K8/K10/K15 六域并汇总十二域；不重训，新数据仍待 WSL 物理验收。
- [`EXP-FWD-022-全局局部分支归因.md`](EXP-FWD-022-全局局部分支归因.md)：冻结 36 个 Global–Local checkpoint，通过 raw/renorm 关断、输出扰动与内部 attribution 区分分支依赖和尺度效应；独立训练需在 G1 人工审阅后另行准入。
- [`full_cell_forward_upgrade_10k.md`](full_cell_forward_upgrade_10k.md)：五个 Full-Wh 升级模型在 N40 的 admission 与 10k 七波训练合同。
- [`field_eigen_te.md`](field_eigen_te.md)：TE Bloch eigenfield、Field FNO 与 adapted PINO。
- [`near_field_surrogate.md`](near_field_surrogate.md)：near-field、NeurOLight 与 Maxwell residual 可行性边界。
- [`EXP-PHY-004-代理选频响应差异.md`](EXP-PHY-004-代理选频响应差异.md)：K5 Full-Wh 全量频谱误差、最大带隙选频稳定性与代表样本 real-MPB/Meep 响应差异。
- [`EXP-PHY-005-TE有效折射率与折叠频率校准.md`](EXP-PHY-005-TE有效折射率与折叠频率校准.md)：在不访问 test、不训练的合同下，用 near-Γ real-MPB 斜率校准 TE 有效折射率并审计全部相邻 gap。
- [`EXP-PHY-006-全BZ带隙边缘加密试点.md`](EXP-PHY-006-全BZ带隙边缘加密试点.md)：四个 validation 结构的局部 full-BZ band-edge 加密 pilot；先判断 9×9 标签风险，不等同于全局 gap 认证。
- [`EXP-PHY-007-validation带隙标签门.md`](EXP-PHY-007-validation带隙标签门.md)：64 个 validation 结构全部完成，但标签门失败；EXP-FWD-016 未解锁。

## Inverse 与 replay

- [EXP-INV-027 v51 生成式基线诊断](EXP-INV-027-v51基线诊断.md)：50k U-Net 配对对照及 DiT、cVAE 几何诊断，预检待完成。
- [EXP-DAT-009 参数化孔形与制造扰动](EXP-DAT-009-参数化孔形与制造扰动.md)：INV-GEN-001 的 D1/D2 数据合同，配置已就绪。
- [EXP-INV-024 物理引导生成模型比较](EXP-INV-024-物理引导生成模型比较.md)：N56 训练、DiT/U-Net/Fourier/PWE 对照合同，配置已就绪。
- [EXP-PHY-008 Meep 伴随与 MPB 验证](EXP-PHY-008-Meep-MPB验证.md)：M9 MPB/Meep 资源与验证合同，配置已就绪。

- [EXP-INV-019 扩散生成物理闭环](EXP-INV-019-扩散生成物理闭环.md)：三族晶胞、无条件 DDPM、随机对照和 MPB 复核，测量完成，目标未命中。

- [EXP-INV-018 生成模型对照](EXP-INV-018-生成模型对照.md)：C05 六模型接口、smoke 和公平比较协议；未运行正式训练。

- [EXP-INV-017 生成式逆向物理可行性](EXP-INV-017-生成式逆向物理可行性.md)：生成式路线首个 Pilot，检查候选几何族与 MPB 目标覆盖；Draft，未运行。

- [梯度链条开发验证](EXP-INV-012-梯度链条开发验证.md)：EXP-INV-012，别名 MVP-INV-001；来源 8、两个参数、冻结主模型、AD–FD 与硬几何 MPB 方向检查。Draft，尚未实施或运行；后续 013–016 覆盖纯代理比较、MPB 代理适配、鲁棒和独立测试，工作包见[可微代理与物理反馈研究](../../docs/planning/鲁棒带隙逆向/研究总方案.md)。
- [旧名义物理反馈开发预检](EXP-INV-011-名义物理反馈开发预检.md)：原位保留 DE 静态/反馈草案与 YAML，规划已由新系列取代，编号不重用。
- [事前排除目标搜索](EXP-INV-010-事前排除目标搜索.md)：有限开发选择证据；不支持新路线的梯度、反馈或正式泛化结论。
- [目标驱动代理搜索](EXP-INV-009-目标驱动代理搜索.md)：保留事前排除不完整的历史失败与原合同。
- [投影校正独立开发验证](EXP-INV-008-投影校正独立开发.md)：EXP-INV-008，保留三 seed、新来源与原数值门；已形成开发记录，具体覆盖和数值失败见[可用性审计](../../docs/results/inverse/鲁棒带隙逆向可用性审计.md)。

- [`generative_inverse.md`](generative_inverse.md)：条件生成式 inverse 的候选/replay 协议历史入口；当前 mixture conditional generator 不是 cVAE 或 diffusion。
- [`a2_inverse_single_seed.md`](a2_inverse_single_seed.md)：A2 单 seed benchmark 与分阶段恢复语义。
- [`a2_inverse_objective_bridge_seed0_v1.md`](a2_inverse_objective_bridge_seed0_v1.md)：Objective-Bridge 100-target seed0。
- [`a2_inverse_objective_bridge_seed0_test625_v1.md`](a2_inverse_objective_bridge_seed0_test625_v1.md)：Objective-Bridge test625 replay。
- [`a2_inverse_surrogate_ablation_v1.md`](a2_inverse_surrogate_ablation_v1.md)：七 surrogate 固定候选池筛选与 promotion gate。

实验 profile 中的 `config_ready`、命令或预期产物不能替代实际运行。正式状态以结果报告和源 artifacts 为准。

- [EXP-INV-020 条件扩散邻域隔离](EXP-INV-020-条件扩散邻域隔离.md)：硬像素条件训练与真实 MPB 复核，Draft。
