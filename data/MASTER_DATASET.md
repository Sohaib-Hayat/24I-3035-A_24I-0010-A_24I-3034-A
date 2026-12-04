# Master dataset used in Iteration 2

| | |
|---|---|
| Release | **master_release_v1** (release date 2026-11-12, Kaggle version 1, uploaded 2026-11-13) |
| Source | https://www.kaggle.com/datasets/memoshine/lifeline-master-dataset |
| Content | 3,622 cases from 75 groups (tier S 1,429, M 1,461, L 440, X 292), 20 CSV tables |
| Local copy | `data/master_v1/` (unzipped, unchanged; 358 MB) |
| SHA-256 of the 20 tables | `44ea4c6504689f5490bcccefc06919c1951472f93b4c0bf649917437a46dc359` (all 20 CSV files concatenated in file-name order; printed by `python run.py info`) |
| Per-file SHA-256 | `data/master_v1/CHECKSUMS.txt` (from the release); all 20 match, checked by `python run.py info` and by `tests/test_loader_pool.py` |

Download (about 86 MB zipped) and unzip into `data/master_v1/`:

```
curl -L -o master_release_v1.zip "https://www.kaggle.com/api/v1/datasets/download/memoshine/lifeline-master-dataset?datasetVersionNumber=1"
mkdir data\master_v1
tar -xf master_release_v1.zip -C data\master_v1
```

## Format and how the loader reads it

The tables and columns are those of our Iteration 1 workbook (`data/cases.xlsx`), plus two columns at the
end of every table: `group_no` (the group that generated the case; a text value, e.g. `43R`) and
`orig_case_id`. `case_id` is `<group_no>-<kk>` and unique. The loader (`src/lifeline/loader.py`)

* accepts a header equal to the Iteration 1 columns, with or without the two trailing master columns;
* reads `cases.csv` fully and, for every other table, indexes the byte range of each case once (every
  table stores a case's rows contiguously and in master order; the loader checks both and rejects a
  file that breaks either). A case is parsed from its byte ranges when first used. The 13 million rows
  never have to be in memory at once (the laptop used has 7.3 GB);
* caches the index in `.cache/` under the SHA-256 of the files (first load about 6.5 s, later 0.5 s);
* keeps every report pair of a case (`Case.report_pairs`); a few groups store several pairs, and module
  E compares the first one.

## Cases this group uses (group seed s = 35)

Section 4.3: a sample of N cases of a tier is the cases of that tier at positions s mod 7, s mod 7 + 7,
... in master order. s mod 7 = 0. `src/lifeline/selection.py` derives every case we use from these samples:

| Role | Cases |
|---|---|
| Test set, tier S (20) | 1-00 1-07 1-14 2-01 2-08 2-15 3-02 3-09 3-16 4-03 4-10 4-17 6-04 6-11 6-18 7-05 7-12 7-19 8-06 8-13 |
| Test set, tier M (20) | 1-20 1-27 1-34 2-21 2-28 2-35 3-22 3-29 3-36 4-23 4-30 4-37 6-24 6-31 6-38 7-25 7-32 7-39 8-26 8-33 |
| Test set, tier L (6) | 1-40 2-41 3-42 4-43 6-44 7-45 |
| Test set, tier X (8) | 1-46 2-49 4-48 7-47 9-46 10-49 12-48 14-47 (two of each trap) |
| Trap cases | 46: 1-46, 47: 7-47, 48: 4-48, 49: 2-49 |
| Seven-day campaign | 1-00 (S), 1-34 (M, landslide), 1-40 (L, landslide), 2-41 (L), 7-47 (trap), 4-48 (trap) |
| Pools (Section 4.3) | start at the first sample case of the tier named in each experiment (pool@1-00, pool@1-20, pool@1-40) |

Our own 50 Iteration 1 cases are in the release as 35-00 ... 35-49 and are identical to `data/cases.xlsx`
(checked by `tests/test_loader_pool.py::test_our_iteration1_cases_are_in_the_master_unchanged`).

## Iteration 1 files

`data/cases.xlsx` and `data/iteration1/` are our Iteration 1 submission (generator, validator with
`validation_report.txt`, approach note). They are kept for reference only; no Iteration 2 result uses them.
