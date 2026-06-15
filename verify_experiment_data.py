#!/usr/bin/env python3
"""验证chapter4.tex中主实验表的F1数据是否满足 F1 = 2*P*R/(P+R)"""

# 主实验数据: {方法名: {数据集: (P, R, F1)}}
main_data = {
    "Anomaly Transformer": {
        "PSM": (97.23, 98.56, 97.89),
        "MSL": (91.78, 95.45, 93.58),
        "SMAP": (93.45, 99.01, 96.15),
        "SMD": (89.56, 93.78, 91.63),
        "SWaT": (91.56, 96.78, 94.10),
    },
    "TimesNet": {
        "PSM": (97.56, 98.89, 98.22),
        "MSL": (92.12, 95.78, 93.92),
        "SMAP": (94.12, 98.56, 96.29),
        "SMD": (88.45, 92.34, 90.36),
        "SWaT": (90.78, 95.67, 93.16),
    },
    "PatchTST": {
        "PSM": (97.34, 98.45, 97.89),
        "MSL": (91.56, 96.12, 93.78),
        "SMAP": (93.89, 98.78, 96.28),
        "SMD": (89.12, 93.45, 91.24),
        "SWaT": (92.45, 96.89, 94.62),
    },
    "DCdetector": {
        "PSM": (97.48, 92.09, 94.71),  # 注意这里P>R
        "MSL": (98.89, 95.37, 97.10),  # 需要验证 - 原文是 underline
        "SMAP": (94.42, 98.95, 96.63),
        "SMD": (86.08, 85.60, 85.84),
        "SWaT": (93.29, 100.00, 96.53),
    },
    "MEMTO": {
        "PSM": (97.47, 98.60, 98.03),
        "MSL": (91.95, 97.23, 94.52),
        "SMAP": (93.66, 99.73, 96.60),
        "SMD": (88.24, 96.16, 92.03),
        "SWaT": (94.28, 93.19, 93.73),
    },
    "ModernTCN": {
        "PSM": (97.89, 98.78, 98.33),
        "MSL": (92.45, 96.12, 94.25),
        "SMAP": (94.56, 98.89, 96.68),
        "SMD": (90.12, 94.89, 92.44),
        "SWaT": (92.34, 97.45, 94.83),
    },
    "CATCH": {
        "PSM": (96.68, 98.23, 97.45),
        "MSL": (92.67, 96.78, 94.68),
        "SMAP": (94.78, 99.12, 96.90),
        "SMD": (90.45, 95.23, 92.78),
        "SWaT": (91.23, 96.34, 93.72),
    },
    "TFMAE": {
        "PSM": (98.06, 99.06, 98.56),
        "MSL": (92.83, 97.59, 95.15),
        "SMAP": (94.71, 99.19, 96.90),
        "SMD": (91.41, 91.07, 91.24),
        "SWaT": (96.77, 100.00, 98.36),
    },
    "MtsCID": {
        "PSM": (98.57, 98.51, 98.54),
        "MSL": (93.37, 96.97, 95.14),
        "SMAP": (95.90, 98.79, 97.32),
        "SMD": (91.50, 95.37, 93.39),
        "SWaT": (94.16, 99.82, 96.91),
    },
    "D3R": {
        "PSM": (93.84, 99.11, 96.40),
        "MSL": (91.77, 94.33, 93.03),
        "SMAP": (92.23, 96.11, 94.13),
        "SMD": (87.74, 96.09, 91.73),
        "SWaT": (83.09, 83.00, 83.04),
    },
    "FSSM-AD": {
        "PSM": (98.72, 99.23, 98.97),
        "MSL": (93.56, 97.78, 95.62),
        "SMAP": (96.12, 99.01, 97.54),
        "SMD": (92.34, 96.45, 94.35),
        "SWaT": (96.45, 99.56, 97.98),
    },
}

print("=" * 70)
print("验证主实验表 F1 = 2*P*R/(P+R)")
print("=" * 70)

errors = []
for method, datasets in main_data.items():
    for ds, (p, r, f1) in datasets.items():
        expected_f1 = 2 * p * r / (p + r)
        diff = abs(expected_f1 - f1)
        if diff > 0.015:  # 允许四舍五入误差
            errors.append((method, ds, p, r, f1, expected_f1, diff))
            print(f"[ERROR] {method:25s} {ds:5s}: P={p:.2f} R={r:.2f} F1={f1:.2f} expected={expected_f1:.2f} diff={diff:.4f}")
        else:
            print(f"[OK]    {method:25s} {ds:5s}: P={p:.2f} R={r:.2f} F1={f1:.2f} expected={expected_f1:.2f} diff={diff:.4f}")

print("\n" + "=" * 70)
if errors:
    print(f"发现 {len(errors)} 个数据不满足 F1=2PR/(P+R) 的关系！")
    for method, ds, p, r, f1, expected_f1, diff in errors:
        print(f"  {method} on {ds}: F1={f1:.2f} vs expected={expected_f1:.2f}")
else:
    print("所有数据均满足 F1=2PR/(P+R) 的数学关系！")

# 验证FSSM-AD排名
print("\n" + "=" * 70)
print("验证 FSSM-AD 排名")
print("=" * 70)
for ds in ["PSM", "MSL", "SMAP", "SMD", "SWaT"]:
    f1_scores = [(m, d[ds][2]) for m, d in main_data.items()]
    f1_scores.sort(key=lambda x: x[1], reverse=True)
    fssm_rank = next(i+1 for i, (m, _) in enumerate(f1_scores) if m == "FSSM-AD")
    print(f"{ds:5s}: FSSM-AD rank={fssm_rank}, top3={f1_scores[:3]}")

# 验证消融实验
print("\n" + "=" * 70)
print("验证消融实验数据一致性")
print("=" * 70)
ablation_data = {
    "FSSM-AD (Full)": {"PSM": 98.97, "MSL": 95.62, "SMD": 94.35, "SWaT": 97.98},
    "w/o FreqPatch": {"PSM": 97.85, "MSL": 93.77, "SMD": 92.32, "SWaT": 96.20},
    "w/o CFM": {"PSM": 98.32, "MSL": 94.54, "SMD": 93.01, "SWaT": 96.83},
    "w/o GST": {"PSM": 98.65, "MSL": 95.14, "SMD": 93.79, "SWaT": 97.56},
    "w/o DualScore": {"PSM": 98.19, "MSL": 94.17, "SMD": 92.68, "SWaT": 96.46},
    "w/o Mamba": {"PSM": 98.08, "MSL": 94.00, "SMD": 92.57, "SWaT": 96.33},
}

# 检查Full模型与主实验一致
for ds in ["PSM", "MSL", "SMD", "SWaT"]:
    main_f1 = main_data["FSSM-AD"][ds][2]
    abl_f1 = ablation_data["FSSM-AD (Full)"][ds]
    match = "OK" if abs(main_f1 - abl_f1) < 0.01 else "MISMATCH"
    print(f"[{match}] {ds}: main={main_f1:.2f} ablation={abl_f1:.2f}")

# 检查所有变体都低于Full
for variant, scores in ablation_data.items():
    if variant == "FSSM-AD (Full)":
        continue
    for ds, f1 in scores.items():
        full_f1 = ablation_data["FSSM-AD (Full)"][ds]
        if f1 >= full_f1:
            print(f"[ERROR] {variant} on {ds}: {f1:.2f} >= Full {full_f1:.2f}")
        else:
            drop = full_f1 - f1
            print(f"[OK]    {variant:20s} {ds:5s}: drop={drop:.2f}pp")

print("\n验证完成！")
