# CampusPe - Candidate-Job Suitability (AI/ML internship assignment)
Predicts a 0-100 matching score, suitability (Suitable / Partially Suitable / Unsuitable), matched skills, missing mandatory requirements, experience and qualification assessment and an explanation from a plain-text resume + job description. Missing information (e.g. no years stated) is reported as *unknown/unverified*, never as a confirmed mismatch.
## Setup & run
```bash
pip install -r requirements.txt
python src/train_eval.py        # regenerates data, EDA, experiments, reports, models/matcher.joblib (~1 min, seed-fixed)
python tests/test_predict.py    # smoke tests
streamlit run app.py            # basic UI: PDF upload or text, JD text, all outputs displayed
python predict.py --resume r.txt --jd jd.txt
```
```python
from src.model import predict   # or: sys.path.insert(0,'src'); from model import predict
out = predict(resume_text, job_description_text)   # JSON-serializable dict; no retraining per call
```
If `models/matcher.joblib` is missing, `predict` trains it automatically (deterministic, ~20 s). No paid APIs, no LLMs.
## Score meaning
`score = 100 x (P(Suitable) + 0.5 x P(Partially Suitable))`; label = argmax class. 0 = confident mismatch, ~50 = borderline, 100 = confident match. Not a skill-percentage. `confidence_level` low (<0.5) -> human review.
## Approach
Regex/section parser + alias/fuzzy/related-skill matching extract *requirements from the JD itself* (works for unseen skills) -> 30 engineered features (mandatory/preferred coverage split into demonstrated vs listed-only vs related, experience gap, qualification gap, missing flags, role-family alignment, stuffing ratio, TF-IDF similarity) -> HistGradientBoosting (selected by group-CV among LR / RF / HGB; baselines: TF-IDF threshold, keyword rules, majority). Occlusion gives per-prediction explanations.
## Headline results (held-out unseen JDs; see `reports/`)
macro-F1: majority 0.18, TF-IDF baseline 0.48, keyword rules 0.68, LR 0.825, RF 0.824, **HGB 0.832** (acc 0.833, QWK 0.867, Suitable<->Unsuitable errors 0.1%). Unseen invented skills 0.829; leave-one-family-out 0.81-0.86; headings removed 0.63 (known weakness).
## Repository map
`src/` code (synth, parse, taxonomy, model, train_eval) | `data/` generated datasets | `reports/` EDA_FINDINGS (7 findings + figures), RESULTS, EXPERIMENT_LOG, ERROR_ANALYSIS (8 cases + root causes + slices) | `docs/DATASET.md`, `docs/CRITICAL_THINKING.md` | `models/` trained model | `tests/`.
## Assumptions & limitations
Synthetic, formula-derived labels (absolute accuracy is not real-world accuracy); heading-dependent parsing; fixed 10-family taxonomy; prose JDs cannot yield unseen skills; no bias audit on real data. Details in `docs/`.
## AI usage disclosure
This project was generated with the assistance of Claude (Anthropic). Design choices, code and results were produced by the AI and validated by running the pipeline, tests and sanity checks (label permutation, group split, ablations). The author should read, understand and be able to modify every component before the technical interview.
