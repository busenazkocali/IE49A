# IE49A · The Bees Algorithm vs. Artificial Bee Colony

## Submission files

| File | Contents |
|---|---|
| `IE49A_BA_vs_ABC_Project_Report_Updated.pdf` | Technical report |
| `IE49A_BA_vs_ABC_Presentation_Updated.pptx` | Presentation with speaker notes |
| `IE49A_BA_vs_ABC_Analysis_Updated.ipynb` | Executable Python source, experiment and analysis |
| `IE49A_BA_vs_ABC_Report_Assets_Updated.zip` | Raw run results, seed and parameter metadata, summary tables and figures |

## Reproduce the experiment

Open the notebook in Jupyter or Google Colab. If packages are missing, run this in a notebook cell:

```python
%pip install numpy==2.3.5 pandas==2.2.3 scipy==1.17.0 matplotlib==3.10.8 jinja2
```

Use Python 3.12 to match the recorded environment. Restart the kernel if required after installing packages, then use **Run All**. The notebook generates the benchmarks internally and writes outputs to `bee_results/` in the working directory.

The run first checks the known optima and evaluation accounting. It then runs 180 tuning trials on separate 15-dimensional cases and selects the settings by mean rank. The final experiment runs 480 trials across four objectives, two dimensionalities and two methods with 30 independent seeds per method and case. Each trial uses exactly 10,000 objective evaluations, including initialisation. The run ends when the evaluation budget is exhausted. The main comparison produces three figures and statistical comparisons. The notebook then runs 180 additional ABC trials on Rastrigin at 10D and 30D. It compares limits of 1d, 4d and 16d using 30 fresh seeds per dimension, shared across limits, and 10,000 evaluations per run. The follow-up adds a fourth figure.

## Output files

- `pilot_runs.csv` and `pilot_ranking.csv` contain pilot trials and the setting rankings.
- `final_runs.csv` contains one row per final trial with the method, benchmark, dimension, seed, budget, final optimality gap and measured seconds.
- `convergence.csv`, `stage_counts.csv` and `record_events.csv` contain best-so-far checkpoints, counts by proposal stage and each new best-so-far event.
- `descriptive_summary.csv`, `statistical_comparisons.csv` and `mechanism_summary.csv` contain the report tables.
- `abc_limit_sensitivity_runs.csv` and `abc_limit_sensitivity_summary.csv` contain the 180 follow-up trials and the six group summaries.
- `experiment_manifest.json` records package versions, benchmark bounds, budgets, thresholds, checkpoints and frozen parameter settings.

The run log should report 480 final trials and 4,800,000 final objective evaluations for the main comparison. The follow-up contributes 1,800,000 additional evaluations. Wall times depend on the environment. 
