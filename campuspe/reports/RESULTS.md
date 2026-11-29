# Results (held-out JDs, 810 pairs; selected by group-CV: **HistGradientBoosting**)

| model | macro_f1 | bal_acc | acc | qwk | f1_U | f1_P | f1_S | false_suitable | severe_err | cv_macro_f1 | train_macro_f1 | logloss | ece |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Baseline A: TF-IDF cosine + thresholds | 0.480 | 0.488 | 0.473 | 0.379 | 0.575 | 0.404 | 0.462 | 0.101 | 0.105 | nan | nan | nan | nan |
| Baseline B: keyword-overlap rules | 0.682 | 0.678 | 0.673 | 0.716 | 0.718 | 0.613 | 0.714 | 0.001 | 0.001 | nan | nan | nan | nan |
| Dummy (majority) | 0.182 | 0.333 | 0.377 | 0.000 | 0.547 | 0.000 | 0.000 | 0.000 | 0.265 | nan | nan | nan | nan |
| Logistic Regression | 0.825 | 0.830 | 0.826 | 0.859 | 0.887 | 0.755 | 0.834 | 0.001 | 0.002 | 0.829 | 0.843 | 0.457 | 0.021 |
| Random Forest | 0.824 | 0.826 | 0.825 | 0.862 | 0.889 | 0.753 | 0.830 | 0.000 | 0.000 | 0.828 | 0.865 | 0.446 | 0.052 |
| HistGradientBoosting | 0.832 | 0.835 | 0.833 | 0.867 | 0.896 | 0.764 | 0.836 | 0.000 | 0.001 | 0.837 | 0.879 | 0.434 | 0.020 |

## Ablation (HGB macro-F1)
- all features: 0.832
- - TF-IDF sim: 0.836
- - evidence split (applied/listed): 0.828
- - experience feats: 0.764
- - qualification feats: 0.833
- - related-skill feats: 0.828
- - missing flags: 0.832
- only mandatory coverage: 0.740

## Robustness (perturbed resumes)
- typos 6%: F1=0.805, prediction agreement=95.1%, mean |score change|=2.3
- shuffled sections: F1=0.828, prediction agreement=98.4%, mean |score change|=0.6
- headings removed: F1=0.631, prediction agreement=68.8%, mean |score change|=15.1
- UPPERCASE: F1=0.832, prediction agreement=100.0%, mean |score change|=0.0

## Unseen-skill test set (3240 pairs, invented skills)
macro-F1=0.829, acc=0.837

## Leave-one-family-out macro-F1
- data_science: 0.826
- backend: 0.852
- frontend: 0.848
- devops: 0.823
- mobile: 0.815
- data_engineering: 0.856
- qa: 0.856
- marketing: 0.816
- finance: 0.849
- hr: 0.809

## Sanity checks
- Permuted-label macro-F1 (should be ~0.33): 0.288
- Random KFold F1 0.840 vs GroupKFold 0.837
- Learning curve (fraction, train F1, test F1): [[0.1, 0.953, 0.782], [0.2, 0.938, 0.792], [0.4, 0.9, 0.817], [0.6, 0.896, 0.82], [0.8, 0.885, 0.824], [1.0, 0.879, 0.832]]
