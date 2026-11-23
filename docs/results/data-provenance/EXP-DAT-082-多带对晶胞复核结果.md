---
title: EXP-DAT-082 多带对晶胞复核结果
summary: 对已有晶胞的 B1、B4、B8 和 B9 带隙独立密集复核。
page_type: evidence
status: draft
audience: 数据与生成式逆向研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-082
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 210条已有开发晶胞带对候选的密集 MPB
dataset_scope: 非对应主带对的已验证开发晶胞
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-082_202611220030
---

# EXP-DAT-082 多带对晶胞复核结果

对已有晶胞的其他带对独立复核，B1、B4、B8、B9 分别有22/22、61/64、57/60、62/64个候选保留稳定正带隙。各组参考频率0.30、0.57、0.78、0.83分别有11、10、8、5个可靠覆盖。[逐组物理结果](../../../runs/20261122/EXP-DAT-082_202611220030/)

这些是原有晶胞的202条带对认证，**不增加不同晶胞总数**。合并后开发集仍有3068个不同晶胞；B1、B4、B8、B9 的认证结构数分别为233、367、317、289，其中 B4 / 0.57 有98个可靠覆盖。真实数据检查逐条核验了所有329条次级带对频谱和晶胞身份，并验证每带对80个全局不同晶胞的分配与1000次连续频率采样。[合并检查](../../../runs/20261122/EXP-DAT-082_202611220030/b8_b9_overlay_validation.json)

候选按已有采样频谱预选，以上比例不是随机晶胞开隙率；同一晶胞可贡献多个带对认证，各带对数量不能相加作为不同晶胞数。
