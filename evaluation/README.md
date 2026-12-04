# Evaluation

Synthetic single-message examples test configured language policies. Development examples informed detector changes; the separate AI-assisted holdout is a limited generalization check.

| Dataset | Cases | Precision | Recall | F1 | Accuracy |
|---|---:|---:|---:|---:|---:|
| Baseline | 75 | 90.00% | 69.23% | 78.26% | 80.00% |
| Development | 75 | 100.00% | 100.00% | 100.00% | 100.00% |
| Holdout | 60 | 84.21% | 50.00% | 62.75% | 68.33% |

Holdout confusion counts: TP 16, TN 25, FP 3, FN 16.

Precision = TP/(TP+FP); recall = TP/(TP+FN); F1 is their harmonic mean; accuracy = (TP+TN)/total. Binary detection and exact policy-set matching differ. Dataset checksums preserve the evaluated files. Retain mismatches rather than hiding them.
