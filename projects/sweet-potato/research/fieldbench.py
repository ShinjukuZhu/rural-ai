"""Budgeted two-stage quality decisions on 48 public sweet-potato cultivar summaries.

Source: Li Xi-You et al. (2024), DOI 10.1155/2024/6645155, Tables 1, 2, 4, 8.
Adaptation: joined tables by cultivar, retained numeric means and relevant columns,
renamed headers. Source paper © Li Xi-You et al., Creative Commons Attribution.
Run with Python 3.10+: python3 fieldbench.py
"""
import argparse
import csv
import io
from collections import defaultdict
from statistics import fmean, pstdev

DATA = """cultivar,institution,skin,flesh,water,starch,protein,ash,fiber,sweetness
Mianzishu-9,Mianyang Academy of Agricultural Sciences,Purple,Purple,65.74,22.07,10.56,3.75,1.38,11.6
Qianshu-18-5-3,Guizhou Academy of Agricultural Sciences,Purple,Purple,69.46,20.49,7.97,3.06,2.28,11
Ganshu-3,Jiangxi Academy of Agricultural Sciences,Red,Purple,73.91,22.7,11.15,2.62,1.36,12
Jiheishu-1,Shandong Academy of Agricultural Sciences,Deep purple,Deep purple,61.54,26.3,12.16,3.97,1.57,12.1
Qianshu-18-8-2,Guizhou Academy of Agricultural Sciences,Light red,White Purple,64.92,24.2,6.59,2.91,1.56,14.2
Pushu-32,Puning Agricultural Science Research Institute,Crimson,Dark orange,72.56,18.89,5.8,3.28,0.88,18.2
Qianshu-5,Guizhou Academy of Agricultural Sciences,Red,Dark orange,74.23,17,8.9,4.02,1.18,11.2
Taishu-14,Tai’an Agricultural Science Research Institute,Dark orange,Dark orange,80.26,10.58,5.52,2.81,1.86,13.6
Sushu-14,Jiangsu Academy of Agricultural Sciences,Red,Dark orange,75.29,16.87,4.29,2.77,1.73,14.6
Ziyunhongxinshu,Local varieties in Guizhou province,Yellow,Dark orange,64.01,13.48,3.58,2.3,1.51,18.5
Hongxiangjiao,Anhui Academy of Agricultural Sciences,Yellow,Dark orange,75.48,14.46,6.97,3,2.21,17.1
Ecaishu-1,Hubei Academy of Agricultural Sciences,Dark orange,Yellow orange,79.04,16.94,4.05,2.93,1.23,14.9
Quanshu-830,Quanzhou Agricultural Science Research Institute,Yellow,Yellow orange,70.76,17.29,6.19,1.89,1.37,12.2
Qianshu-407,Guizhou Academy of Agricultural Sciences,Red,Yellow orange,68.23,17.68,5.88,3.88,1.46,14.7
Wancaishu-19,Chongqing Three Gorges Academy of Agricultural Sciences,Deep purple,Yellow orange,77.19,18.5,4.94,2.19,2.49,15.6
Qianshu-18-5-4,Guizhou Academy of Agricultural Sciences,Red,Light orange,70.2,22.39,6.73,2.71,1.83,13.7
Kaoshu,Local varieties in Guizhou province,Crimson,Light orange,73.86,15.76,5.33,2.62,1.17,15.6
Qianshu-1,Guizhou Academy of Agricultural Sciences,Red,Yellow,67.46,23.78,4.03,2.4,2.37,17.2
Jishu-26,Shandong Academy of Agricultural Sciences,Red,Yellow,72.07,17.35,4.04,2.75,1.64,17.6
Pushu-53,Putian Agricultural Science Research Institute,Red,Yellow,76.36,16.53,9.01,3.8,1.56,13.7
Zhanjiangcaitaishu-71,Zhanjiang Agricultural Science Research Institute,Pale yellow,Yellow,79.39,15.93,7.76,3.35,1.15,12.2
Tongshu-2,Tongren Agricultural Science Research Institute,Red,Yellow,67.13,25.68,8.09,2.05,1.5,13.5
Sushu-24,Jiangsu Academy of Agricultural Sciences,Red,Yellow,66.07,22.41,7.95,3.05,2.02,14
Qianshu-14,Guizhou Academy of Agricultural Sciences,Red,Yellow,66.07,26.37,2,2.15,1.26,16.6
Anna,Weihai Academy of Agricultural Sciences,Red,Yellow,61,17.46,8.99,2.22,0.62,18.1
Wanshankaoshu,Local varieties in Guizhou province,Yellow,Yellow,68,21.89,5.44,2.46,0.96,18.5
Chuanshu-1386-4,Sichuan academy of agricultural sciences,Red,Yellow,71.12,18.31,7.69,2.9,1.43,15.5
Qianshu-18-6-6,Guizhou Academy of Agricultural Sciences,Crimson,Pale yellow,70.75,18.17,8.51,2.51,1.58,13.5
Xiangcaishu-2,Hunan Academy of Agricultural Sciences,Red,Pale yellow,76.97,19.38,8.39,2.5,1.16,17.6
Fushu-23,Fujian Academy of Agricultural Sciences,Yellow,Pale yellow,75.79,17.53,7.97,2.2,0.96,18.5
Huangyecaishu,Zhanjiang Agricultural Science Research Institute,Pale yellow,Pale yellow,72.33,16.72,8.79,2.93,2.44,13.1
Fushu-7-6,Fujian Academy of Agricultural Sciences,Light red,Pale yellow,76.89,16.18,11.23,3.19,2.39,14.7
Qianshu-12,Guizhou Academy of Agricultural Sciences,Yellow,Pale yellow,72.96,15.96,7.8,3.21,2.05,14.5
Nanshu-99,Nanchong Academy of Agricultural Sciences,Purplish red,Pale yellow,74.68,28.08,7.8,3.25,1.81,15.3
Wanshu-9,Chongqing Three Gorges Academy of Agricultural Sciences,Red,Pale yellow,76.83,22.49,4.33,2.81,1.45,15.8
Qianshu-18-6-1,Guizhou Academy of Agricultural Sciences,Red,Pale yellow,66.95,18.48,10.22,2.46,1.45,15.2
Guangcaishu-3,Guangdong Academy of Agricultural Sciences,Pale yellow,White,75.51,17.45,8.48,2.9,3.52,13.5
Guangcaishu-5,Guangdong Academy of Agricultural Sciences,Pale yellow,White,77.82,16.86,5.32,1.99,2.16,13.2
Qianshu-2,Guizhou Academy of Agricultural Sciences,Red,White,66.45,21.21,5.95,2.78,0.54,13.5
Xiangshu-18,Hunan Academy of Agricultural Sciences,Red,White,74.82,15.48,7.31,2.88,2.09,10.9
Qianshu-11,Guizhou Academy of Agricultural Sciences,Red,White,66.95,18.48,10.22,2.46,1.45,10
Chuancaishu-211,Sichuan academy of agricultural sciences,Light red,White,76.92,15.98,4.83,2.51,1.71,12.7
Qianshu-18-5-2,Guizhou Academy of Agricultural Sciences,Red,White,69.23,22.87,8.18,1.92,0.98,12.5
Qiancaishu-1,Guizhou Academy of Agricultural Sciences,Pale yellow,White,76.67,14.9,7.46,3.41,1.75,10.6
Qiancaishu-2,Guizhou Academy of Agricultural Sciences,Light red,White,78.83,21.37,8.31,2.58,2.34,12.2
Fushu-18,Fujian Academy of Agricultural Sciences,Yellow,White,75.74,18.56,4.46,1.72,1.21,14.5
Zhanjiangxiyecaishu,Zhanjiang Agricultural Science Research Institute,Pale yellow,White,78.21,16.19,8.74,2.95,1.78,11.6
Xushu-18,Xuzhou Academy of Agricultural Sciences,Purple,White,67.53,18.09,7.33,2.98,2.14,17.5
"""
CHEM = ("water", "starch", "protein", "ash", "fiber")
COLORS = ("skin", "flesh")
PENALTY = 10.0


def fit_ridge(features, targets):
    count = len(features[0])
    columns = list(zip(*features))
    a = [
        [
            sum(x * y for x, y in zip(left, right))
            + (PENALTY if i == j and i else 0.0)
            for j, right in enumerate(columns)
        ] + [sum(x * y for x, y in zip(left, targets))]
        for i, left in enumerate(columns)
    ]
    for col in range(count):
        pivot = max(range(col, count), key=lambda row: abs(a[row][col]))
        a[col], a[pivot] = a[pivot], a[col]
        divisor = a[col][col]
        a[col] = [x / divisor for x in a[col]]
        for row in range(count):
            if row != col:
                factor = a[row][col]
                a[row] = [x - factor * y for x, y in zip(a[row], a[col])]
    weights = [row[-1] for row in a]
    return lambda inputs: sum(x * y for x, y in zip(inputs, weights))


def fit(rows, labels, numeric=()):
    moments = {}
    for field in numeric:
        values = [row[field] for row in rows]
        moments[field] = fmean(values), pstdev(values) or 1.0
    levels = [
        (field, level) for field in COLORS
        for level in sorted({row[field] for row in rows})
    ]

    def encode(row):
        return [1.0] + [
            (row[field] - mean) / scale for field, (mean, scale) in moments.items()
        ] + [float(row[field] == level) for field, level in levels]

    predict = fit_ridge([encode(row) for row in rows], labels)
    return lambda row: predict(encode(row))


def split(rows, folds):
    groups = defaultdict(list)
    for row in rows:
        groups[row["institution"].casefold().strip()].append(row)
    bins = [[] for _ in range(min(folds, len(groups)))]
    assert len(bins) >= 2
    for group in sorted(groups.values(), key=lambda g: (-len(g), g[0]["institution"])):
        min(bins, key=len).extend(group)
    for test in bins:
        held = {row["institution"].casefold().strip() for row in test}
        fingerprints = {tuple(row[key] for key in CHEM) for row in test}
        train = [
            row for row in rows
            if row["institution"].casefold().strip() not in held
            and tuple(row[key] for key in CHEM) not in fingerprints
        ]
        assert train and test
        yield train, test


def loss(estimate, observed, threshold, false_accept):
    accepted, qualifies = estimate >= threshold, observed >= threshold
    if accepted == qualifies:
        return 0.0
    return false_accept if accepted else 1.0


def evaluations(rows, threshold, false_accept):
    for train, test in split(rows, 5):
        calibration, improvements = [], []
        for inner_train, inner_test in split(train, 4):
            labels = [row["sweetness"] for row in inner_train]
            cheap, full = fit(inner_train, labels), fit(inner_train, labels, CHEM)
            for row in inner_test:
                low, high = cheap(row), full(row)
                actual = row["sweetness"]
                calibration.append({
                    **row, "margin": abs(low - threshold), "score": low,
                })
                improvements.append(
                    loss(low, actual, threshold, false_accept)
                    - loss(high, actual, threshold, false_accept)
                )
        value = fit(calibration, improvements, ("margin", "score"))
        labels = [row["sweetness"] for row in train]
        cheap, full = fit(train, labels), fit(train, labels, CHEM)
        cases = []
        for row in test:
            low, high = cheap(row), full(row)
            actual = row["sweetness"]
            margin = abs(low - threshold)
            base = loss(low, actual, threshold, false_accept)
            benefit = base - loss(high, actual, threshold, false_accept)
            expected_gain = value({**row, "margin": margin, "score": low})
            cases.append((base, benefit, -margin, expected_gain,
                          abs(low - actual), abs(high - actual)))
        yield cases


def expected_top_benefit(scores, benefits, quota):
    """Exact expected benefit at the budget, breaking score ties uniformly."""
    groups = defaultdict(list)
    for score, benefit in zip(scores, benefits):
        groups[score].append(benefit)
    total = 0.0
    for score in sorted(groups, reverse=True):
        tied = groups[score]
        take = min(quota, len(tied))
        total += take * fmean(tied)
        quota -= take
        if not quota:
            break
    return total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--threshold", type=float, default=15, choices=(14, 15, 16))
    parser.add_argument("--false-accept", type=float, default=2, choices=(1, 2, 3))
    args = parser.parse_args()
    rows = list(csv.DictReader(io.StringIO(DATA)))
    for row in rows:
        for key in CHEM + ("sweetness",):
            row[key] = float(row[key])
    assert len(rows) == len({row["cultivar"] for row in rows}) == 48

    folds = list(evaluations(rows, args.threshold, args.false_accept))
    base = sum(item[0] for fold in folds for item in fold)
    print(f"{len(rows)} cultivars; {len(folds)} outer folds; 4 inner folds")
    print(f"Score MAE: colors {fmean(case[4] for fold in folds for case in fold):.3f}; "
          f"all features {fmean(case[5] for fold in folds for case in fold):.3f}")
    print(f"Threshold {args.threshold:g}; false-accept loss {args.false_accept:g}; false-reject loss 1")
    print("Measurements  Cheap-only   Random   Margin  Expected-gain  Oracle")
    for fraction in (0, 0.25, 0.5, 0.75, 1):
        savings = [0.0] * 4
        measured = 0
        for fold in folds:
            quota = int(fraction * len(fold) + 0.5)
            measured += quota
            _, benefits, margins, values, _, _ = zip(*fold)
            savings[0] += expected_top_benefit([0] * len(fold), benefits, quota)
            savings[1] += expected_top_benefit(margins, benefits, quota)
            savings[2] += expected_top_benefit(values, benefits, quota)
            savings[3] += expected_top_benefit(benefits, benefits, quota)
        assert all(savings[3] >= realized - 1e-9 for realized in savings)
        if measured in (0, len(rows)):
            assert max(savings) - min(savings) < 1e-9
        risk = [(base - saving) / len(rows) for saving in savings]
        print(f"{measured:>5}/{len(rows)}  {(base / len(rows)):>10.3f}"
              + "".join(f"{value:>10.3f}" for value in risk))


if __name__ == "__main__":
    main()
