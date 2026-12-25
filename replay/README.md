# Which Savanty rows produced the published tables?

At [c4d504a](https://github.com/Skelf-Research/savanty/tree/c4d504a934253acf9b83f370840a76dab992bbc3/results), the CSV reports 30 observations for every model and system. The supplied JSONL contains only 13 or 14 Qwen rows per system. **No subset of those archived records can reproduce the CSV sample counts.** The discrepancy concerns the link between the archive and the reports. The intended source snapshot is unknown.

Run from this checkout with Python and the standard library.

```sh
python3 -I -B replay/check_tables.py > observed.txt
diff -u replay/observed.txt observed.txt
```

The script verifies the six [input digests](inputs.sha256) and runs the original `results/tables.py` in a temporary directory. It also counts pairs independently, checks uniqueness of each (model, system, problem) key and compares the ID, domain, size, variant, feasibility and optimum with the 77 benchmark files. All 812 records agree on those fields. This cannot check the full text, constraints or original generations because the rows do not contain them. Tested with Python 3.9.6 and 3.12.16. Preserve the original line endings when checking out.

| Model | Archived CSV counts B1–B5 | Counts in rows.jsonl B1–B5 |
| --- | --- | --- |
| deepseek-v3.2 | 30 each | 72 each |
| gemma4:31b | 30 each | 77 each |
| qwen3.5:397b | 30 each | 14, 14, 13, 13, 13 |
| **Total** | **450** | **812** |

Only 13 problem IDs have all 15 model/system combinations. The generator includes 33 recorded errors and pools the available rows. Its overall table uses all variants. Its variant table displays feasible, tight and infeasible only, omitting the stress and XL columns.

| Generated field | Checked in | Rebuilt from supplied rows |
| --- | ---: | ---: |
| B4 feasibility accuracy | 72.2% | 83.3% |
| B5 feasibility accuracy | 76.7% | 92.0% |
| Matched model/problem pairs | 90 | 162 |
| B5 only / B4 only / both / neither | 4 / 0 / 65 / 21 | 17 / 3 / 132 / 10 |
| Sign-test p printed by the generator | 0.125 | 0.002577 |

See [both outputs](observed.txt). These cohorts differ and share problems across models. The p-values reproduce the program's output without assessing independence or supporting a comparison between cohorts. No model calls or edits to the tracked reports. If the CSV refers to an earlier run, publishing that input file with a digest would preserve both histories.

Prepared with Codex.
