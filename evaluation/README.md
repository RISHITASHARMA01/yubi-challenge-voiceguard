# Evaluation — v1.3.0

| Dataset | Cases | Precision | Recall | F1 | Accuracy |
|---|---:|---:|---:|---:|---:|
| development | 75 | 100.00% | 100.00% | 100.00% | 100.00% |
| former_holdout | 60 | 100.00% | 100.00% | 100.00% | 100.00% |
| fresh_review | 30 | 100.00% | 86.67% | 92.86% | 93.33% |

| Policy | Precision | Recall | Detected positives |
|---|---:|---:|---:|
| P001 | 100.00% | 100.00% | 5/5 |
| P002 | 100.00% | 100.00% | 3/3 |
| P006 | 100.00% | 33.33% | 1/3 |
| P007 | 100.00% | 100.00% | 2/2 |
| P008 | 100.00% | 100.00% | 3/3 |

The former holdout informed tuning. The fresh 30 cases were AI-assisted, not independent human validation. Precision 13/13 (95% Wilson interval 77.2–100%); recall 13/15 (62.1–96.3%). These intervals do not account for dataset bias. Financial promises were detected in only 1/3 positive cases. Multi-turn semantic and multilingual coverage remain limited. A claimed trusted credential-entry channel is a language heuristic, not authenticated channel evidence.

Frozen dataset checksums and historical reports are retained. Binary detection differs from exact policy-set agreement.
