# Practical Lab 1 — Streaming Data for Predictive Maintenance with Linear Regression-Based Alerts

## Project overview
This submission extends the uploaded **Data Stream Visualization Workshop** pipeline instead of replacing it.

Original workshop flow:  
**CSV telemetry → stream simulation → relational database → live visualization → anomaly flags**

This submission adds the missing assignment layer:  
**training data in DB → linear regression by axis → residual analysis → data-driven thresholds → synthetic streaming test data → alert/error engine → event logging → visual evidence**

## Source-of-truth continuity
This project was built directly from the uploaded workshop assets:

- `DataStreamVisualization_workshop.ipynb` supplied the streaming pattern, SQLite persistence pattern, and dashboard idea.
- `Linear_Regression_Architecture_Workshop_v3` supplied the modular `src/` style, config-driven structure, and regression workflow design.
- The training data remains the provided robot telemetry CSV.

## What this project does
1. Loads the training telemetry CSV.
2. Pushes the training data into a relational database table.
3. Trains **8 univariate linear regression models**:
   - `Time → Axis #1`
   - `Time → Axis #2`
   - ...
   - `Time → Axis #8`
4. Computes residuals for every axis.
5. Discovers thresholds from the residual distributions:
   - `MinC = 95th percentile of |residual|`
   - `MaxC = 99th percentile of |residual|`
   - `T = 4.0 seconds`
6. Generates a synthetic testing stream with the same schema and similar mean/std behavior as the training data, then injects sustained deviations.
7. Simulates streaming of the synthetic data into the database.
8. Detects:
   - **Alert** when deviation ≥ `MinC` for ≥ `T` seconds continuously
   - **Error** when deviation ≥ `MaxC` for ≥ `T` seconds continuously
9. Logs events to CSV and to a database table.
10. Saves regression and residual plots.

## Repository structure
```text
practical_lab1_submission/
├── data/
│   ├── RMBR4-2_export_test.csv
│   └── synthetic_stream_test.csv
├── notebooks/
│   └── Practical_Lab_1_Predictive_Maintenance.ipynb
├── output/
│   ├── lab_stream.db
│   ├── maintenance_events.csv
│   ├── regression_summary.csv
│   ├── thresholds.csv
│   ├── synthetic_scored_stream.csv
│   └── plots/
├── src/
│   ├── config.py
│   ├── data_loader.py
│   ├── database.py
│   ├── regression.py
│   ├── thresholds.py
│   ├── alerts.py
│   ├── streaming.py
│   ├── visualization.py
│   └── pipeline.py
├── run_pipeline.py
├── requirements.txt
├── .env.example
└── README.md
```

## Threshold logic
Thresholds are discovered from the **training residuals** for each axis:

- `residual = observed current - regression prediction`
- `|residual|` captures absolute deviation from expected current
- `MinC` is set to the **95th percentile** of `|residual|`
- `MaxC` is set to the **99th percentile** of `|residual|`
- `T` is set to **4.0 seconds**, which is slightly above two sample intervals and approximately three consecutive readings in this dataset

This makes the rule evidence-based and aligned with predictive maintenance:
- avoid reacting to a single noisy spike
- react when the deviation is both **large** and **persistent**

## Database integration
The code is ready for **Neon/PostgreSQL** through the `DATABASE_URL` environment variable.

Example:
```bash
set DATABASE_URL=postgresql+psycopg2://USER:PASSWORD@HOST/DBNAME?sslmode=require
python run_pipeline.py
```

If `DATABASE_URL` is not provided, the code defaults to a local SQLite database for reproducible grading.

## How to run
### 1. Create and activate a virtual environment
```bash
python -m venv venv
```

Windows:
```bash
venv\Scripts\activate
```

macOS/Linux:
```bash
source venv/bin/activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the pipeline
```bash
python run_pipeline.py
```

### 4. Run the notebook
```bash
jupyter notebook
```

Then open:
```text
notebooks/Practical_Lab_1_Predictive_Maintenance.ipynb
```

## Output files
- `output/regression_summary.csv` — slope, intercept, residual statistics per axis
- `output/thresholds.csv` — discovered MinC, MaxC, T values
- `output/maintenance_events.csv` — detected alert/error events
- `output/synthetic_scored_stream.csv` — synthetic stream with predictions and residuals
- `output/plots/` — regression plots and residual plots

## Important honesty note
The uploaded files did **not** include Neon credentials.  
Because of that, this project includes production-ready PostgreSQL/Neon support through `DATABASE_URL`, but the actual credential values must be supplied by the user or instructor environment.

## Interpretation
This project uses time as the independent variable exactly as requested by the lab. In this dataset, the axis-vs-time linear trends are weak, so the regression lines are close to flat. That is not a mistake; it is an honest result from the provided data. The useful signal comes from the **residual deviations around the expected baseline**, which is why the threshold discovery step is the center of the predictive-maintenance logic.
