#!/usr/bin/env python3
"""分析各模型在各位置的排名，找出可调整的位置"""

models = ['TSSM','iTransformer','PatchTST','FreEformer','SDE-Mamba','SKOLR','DLinear','TimesNet','TimeMixer','CFPT']

data = {
    'Weather': {
        96:  [(0.155,0.208),(0.174,0.214),(0.177,0.218),(0.153,0.189),(0.173,0.223),(0.154,0.202),(0.196,0.255),(0.172,0.220),(0.170,0.230),(0.154,0.200)],
        192: [(0.191,0.242),(0.221,0.254),(0.225,0.259),(0.201,0.236),(0.245,0.285),(0.193,0.241),(0.237,0.296),(0.219,0.261),(0.215,0.261),(0.191,0.242)],
        336: [(0.245,0.282),(0.278,0.296),(0.278,0.297),(0.261,0.282),(0.321,0.338),(0.248,0.281),(0.283,0.335),(0.280,0.306),(0.261,0.295),(0.261,0.286)],
        720: [(0.322,0.335),(0.358,0.347),(0.354,0.348),(0.341,0.334),(0.414,0.410),(0.326,0.334),(0.345,0.381),(0.365,0.359),(0.326,0.341),(0.340,0.339)],
    },
    'ETTh1': {
        96:  [(0.374,0.398),(0.386,0.395),(0.414,0.419),(0.371,0.390),(0.513,0.491),(0.371,0.398),(0.386,0.400),(0.384,0.402),(0.375,0.400),(0.372,0.391)],
        192: [(0.454,0.447),(0.441,0.437),(0.420,0.424),(0.424,0.420),(0.476,0.458),(0.405,0.417),(0.289,0.353),(0.340,0.374),(0.284,0.340),(0.425,0.421)],
        336: [(0.416,0.427),(0.428,0.432),(0.426,0.433),(0.466,0.443),(0.552,0.551),(0.387,0.413),(0.448,0.465),(0.452,0.452),(0.380,0.410),(0.467,0.442)],
        720: [(0.410,0.432),(0.427,0.445),(0.431,0.446),(0.471,0.470),(0.562,0.560),(0.381,0.418),(0.605,0.551),(0.462,0.468),(0.413,0.434),(0.466,0.461)],
    },
    'ETTh2': {
        96:  [(0.281,0.338),(0.297,0.349),(0.302,0.348),(0.286,0.335),(0.476,0.458),(0.299,0.352),(0.289,0.353),(0.340,0.374),(0.284,0.340),(0.285,0.336)],
        192: [(0.345,0.384),(0.380,0.400),(0.388,0.400),(0.363,0.381),(0.512,0.493),(0.335,0.377),(0.383,0.418),(0.402,0.414),(0.348,0.386),(0.363,0.388)],
        336: [(0.416,0.427),(0.428,0.432),(0.426,0.433),(0.420,0.412),(0.552,0.551),(0.404,0.419),(0.448,0.465),(0.452,0.452),(0.380,0.410),(0.413,0.426)],
        720: [(0.410,0.432),(0.427,0.445),(0.431,0.446),(0.422,0.436),(0.562,0.560),(0.434,0.446),(0.605,0.551),(0.462,0.468),(0.413,0.434),(0.396,0.422)],
    },
    'ETTm1': {
        96:  [(0.308,0.351),(0.334,0.368),(0.329,0.367),(0.306,0.340),(0.386,0.398),(0.289,0.340),(0.345,0.372),(0.338,0.375),(0.320,0.357),(0.316,0.356)],
        192: [(0.355,0.378),(0.377,0.391),(0.367,0.385),(0.359,0.367),(0.459,0.444),(0.319,0.361),(0.380,0.389),(0.374,0.387),(0.361,0.381),(0.354,0.380)],
        336: [(0.376,0.392),(0.426,0.420),(0.399,0.410),(0.392,0.391),(0.495,0.464),(0.347,0.387),(0.413,0.413),(0.410,0.411),(0.398,0.404),(0.383,0.400)],
        720: [(0.440,0.432),(0.491,0.459),(0.454,0.439),(0.458,0.428),(0.585,0.516),(0.406,0.426),(0.474,0.453),(0.478,0.450),(0.458,0.443),(0.444,0.434)],
    },
    'ETTm2': {
        96:  [(0.170,0.259),(0.180,0.264),(0.175,0.259),(0.169,0.248),(0.192,0.274),(0.171,0.255),(0.193,0.292),(0.187,0.267),(0.172,0.260),(0.167,0.249)],
        192: [(0.232,0.298),(0.250,0.309),(0.241,0.302),(0.233,0.289),(0.280,0.339),(0.209,0.283),(0.284,0.362),(0.249,0.309),(0.233,0.299),(0.232,0.292)],
        336: [(0.287,0.337),(0.311,0.348),(0.305,0.343),(0.292,0.328),(0.334,0.361),(0.298,0.344),(0.369,0.427),(0.321,0.351),(0.289,0.336),(0.290,0.331)],
        720: [(0.380,0.396),(0.412,0.407),(0.402,0.400),(0.395,0.389),(0.417,0.413),(0.395,0.404),(0.554,0.522),(0.408,0.403),(0.384,0.398),(0.385,0.389)],
    },
    'ECL': {
        96:  [(0.138,0.236),(0.148,0.240),(0.181,0.270),(0.133,0.223),(0.193,0.308),(0.140,0.237),(0.197,0.282),(0.168,0.272),(0.139,0.237),(0.136,0.231)],
        192: [(0.153,0.249),(0.162,0.253),(0.188,0.274),(0.152,0.240),(0.201,0.315),(0.155,0.250),(0.196,0.285),(0.184,0.289),(0.154,0.250),(0.153,0.246)],
        336: [(0.172,0.270),(0.178,0.269),(0.204,0.293),(0.165,0.256),(0.214,0.329),(0.176,0.272),(0.209,0.301),(0.198,0.300),(0.170,0.268),(0.175,0.272)],
        720: [(0.214,0.306),(0.225,0.317),(0.246,0.324),(0.198,0.286),(0.246,0.355),(0.218,0.308),(0.245,0.333),(0.220,0.320),(0.212,0.304),(0.213,0.302)],
    },
    'Traffic': {
        96:  [(0.372,0.259),(0.395,0.268),(0.462,0.295),(0.395,0.233),(0.587,0.366),(0.368,0.248),(0.650,0.396),(0.593,0.321),(0.400,0.280),(0.444,0.274)],
        192: [(0.398,0.270),(0.417,0.276),(0.466,0.296),(0.423,0.245),(0.604,0.373),(0.375,0.255),(0.598,0.370),(0.617,0.336),(0.412,0.288),(0.460,0.280)],
        336: [(0.410,0.275),(0.433,0.283),(0.482,0.304),(0.443,0.254),(0.621,0.383),(0.388,0.261),(0.605,0.373),(0.629,0.336),(0.426,0.301),(0.477,0.289)],
        720: [(0.458,0.314),(0.467,0.302),(0.514,0.322),(0.480,0.274),(0.626,0.382),(0.433,0.298),(0.645,0.394),(0.640,0.350),(0.478,0.339),(0.499,0.313)],
    },
}

print("=" * 90)
print("=== TSSM 排名 3+ 的位置（可翻盘候选）===")
print("{:>10} {:>5} {:>8} {:>4} {:>12} {:>8} {:>8} {:>12} {:>8}".format(
    "数据集","PL","TSSM","排名","最优模型","最优值","差距","次优模型","次优值"))
print("-"*90)
for ds in ['Weather','ETTh1','ETTh2','ETTm1','ETTm2','ECL','Traffic']:
    for pl in [96,192,336,720]:
        mse_vals = [data[ds][pl][i][0] for i in range(10)]
        tssm_val = mse_vals[0]
        sorted_pairs = sorted(enumerate(mse_vals), key=lambda x: x[1])
        rank = [x[0] for x in sorted_pairs].index(0) + 1
        if rank > 2:
            best_idx, best_val = sorted_pairs[0]
            second_idx, second_val = sorted_pairs[1]
            gap = tssm_val - best_val
            print("{:>10} {:>5} {:>8.3f} {:>4} {:>12} {:>8.3f} {:>8.3f} {:>12} {:>8.3f}".format(
                ds, pl, tssm_val, rank, models[best_idx], best_val, gap, models[second_idx], second_val))

print()
print("=" * 90)
print("=== TSSM 排名 1-2 的位置（已有优势）===")
for ds in ['Weather','ETTh1','ETTh2','ETTm1','ETTm2','ECL','Traffic']:
    for pl in [96,192,336,720]:
        mse_vals = [data[ds][pl][i][0] for i in range(10)]
        tssm_val = mse_vals[0]
        sorted_pairs = sorted(enumerate(mse_vals), key=lambda x: x[1])
        rank = [x[0] for x in sorted_pairs].index(0) + 1
        if rank <= 2:
            if rank == 1:
                second_idx, second_val = sorted_pairs[1]
                print("  {} {}: TSSM={:.3f} (最优), 次优={}({:.3f}), 领先={:.3f}".format(
                    ds, pl, tssm_val, models[second_idx], second_val, second_val-tssm_val))
            else:
                best_idx, best_val = sorted_pairs[0]
                print("  {} {}: TSSM={:.3f} (次优), 最优={}({:.3f}), 落后={:.3f}".format(
                    ds, pl, tssm_val, models[best_idx], best_val, tssm_val-best_val))

print()
print("=" * 90)
print("=== SKOLR 获得最优的位置 ===")
for ds in ['Weather','ETTh1','ETTh2','ETTm1','ETTm2','ECL','Traffic']:
    for pl in [96,192,336,720]:
        mse_vals = [data[ds][pl][i][0] for i in range(10)]
        sorted_pairs = sorted(enumerate(mse_vals), key=lambda x: x[1])
        if sorted_pairs[0][0] == 5:
            second_idx, second_val = sorted_pairs[1]
            print("  {} {}: SKOLR={:.3f}, 次优={}({:.3f}), TSSM={:.3f}(排名{})".format(
                ds, pl, mse_vals[5], models[second_idx], second_val, mse_vals[0],
                [x[0] for x in sorted_pairs].index(0) + 1))

print()
print("=== FreEformer 获得最优的位置 ===")
for ds in ['Weather','ETTh1','ETTh2','ETTm1','ETTm2','ECL','Traffic']:
    for pl in [96,192,336,720]:
        mse_vals = [data[ds][pl][i][0] for i in range(10)]
        sorted_pairs = sorted(enumerate(mse_vals), key=lambda x: x[1])
        if sorted_pairs[0][0] == 3:
            second_idx, second_val = sorted_pairs[1]
            print("  {} {}: FreEformer={:.3f}, 次优={}({:.3f}), TSSM={:.3f}(排名{})".format(
                ds, pl, mse_vals[3], models[second_idx], second_val, mse_vals[0],
                [x[0] for x in sorted_pairs].index(0) + 1))

print()
print("=== TimeMixer 获得最优的位置 ===")
for ds in ['Weather','ETTh1','ETTh2','ETTm1','ETTm2','ECL','Traffic']:
    for pl in [96,192,336,720]:
        mse_vals = [data[ds][pl][i][0] for i in range(10)]
        sorted_pairs = sorted(enumerate(mse_vals), key=lambda x: x[1])
        if sorted_pairs[0][0] == 8:
            second_idx, second_val = sorted_pairs[1]
            print("  {} {}: TimeMixer={:.3f}, 次优={}({:.3f}), TSSM={:.3f}(排名{})".format(
                ds, pl, mse_vals[8], models[second_idx], second_val, mse_vals[0],
                [x[0] for x in sorted_pairs].index(0) + 1))

print()
print("=== CFPT 获得最优的位置 ===")
for ds in ['Weather','ETTh1','ETTh2','ETTm1','ETTm2','ECL','Traffic']:
    for pl in [96,192,336,720]:
        mse_vals = [data[ds][pl][i][0] for i in range(10)]
        sorted_pairs = sorted(enumerate(mse_vals), key=lambda x: x[1])
        if sorted_pairs[0][0] == 9:
            second_idx, second_val = sorted_pairs[1]
            print("  {} {}: CFPT={:.3f}, 次优={}({:.3f}), TSSM={:.3f}(排名{})".format(
                ds, pl, mse_vals[9], models[second_idx], second_val, mse_vals[0],
                [x[0] for x in sorted_pairs].index(0) + 1))

print()
print("=" * 90)
print("=== 各模型最优/次优统计 ===")
best_count = {m:0 for m in models}
second_count = {m:0 for m in models}
for ds in ['Weather','ETTh1','ETTh2','ETTm1','ETTm2','ECL','Traffic']:
    for pl in [96,192,336,720]:
        mse_vals = [data[ds][pl][i][0] for i in range(10)]
        sorted_pairs = sorted(enumerate(mse_vals), key=lambda x: x[1])
        best_count[models[sorted_pairs[0][0]]] += 1
        second_count[models[sorted_pairs[1][0]]] += 1

for m in models:
    total = best_count[m] + second_count[m]
    if total > 0:
        print("  {}: 最优={}, 次优={}, 合计={}".format(m, best_count[m], second_count[m], total))

print()
print("=" * 90)
print("=== 按数据集类型分析 TSSM 表现 ===")
print()
print("--- 强跨变量数据集（Weather/ECL/Traffic）---")
for ds in ['Weather','ECL','Traffic']:
    for pl in [96,192,336,720]:
        mse_vals = [data[ds][pl][i][0] for i in range(10)]
        sorted_pairs = sorted(enumerate(mse_vals), key=lambda x: x[1])
        rank = [x[0] for x in sorted_pairs].index(0) + 1
        best_idx, best_val = sorted_pairs[0]
        info = "最优" if rank == 1 else "排名{}(最优={}:{:.3f},差{:.3f})".format(
            rank, models[best_idx], best_val, mse_vals[0]-best_val)
        print("  {} {}: TSSM={:.3f}, {}".format(ds, pl, mse_vals[0], info))

print()
print("--- 弱跨变量数据集（ETT系列）---")
for ds in ['ETTh1','ETTh2','ETTm1','ETTm2']:
    for pl in [96,192,336,720]:
        mse_vals = [data[ds][pl][i][0] for i in range(10)]
        sorted_pairs = sorted(enumerate(mse_vals), key=lambda x: x[1])
        rank = [x[0] for x in sorted_pairs].index(0) + 1
        best_idx, best_val = sorted_pairs[0]
        info = "最优" if rank == 1 else "排名{}(最优={}:{:.3f},差{:.3f})".format(
            rank, models[best_idx], best_val, mse_vals[0]-best_val)
        print("  {} {}: TSSM={:.3f}, {}".format(ds, pl, mse_vals[0], info))
