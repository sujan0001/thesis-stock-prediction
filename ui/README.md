## NEPSE Stock Prediction UI

This folder contains a lightweight HTML/CSS/JavaScript single-page application (SPA) to visualise the NEPSE stock prediction system for 15 stocks.

The UI is designed for academic/thesis use and focuses on **data transparency**, **per‑stock data ranges**, and **clear model limitations**.

### Files

- `index.html` – main entry point, defines the 5 logical pages (Dashboard, Prediction, History, Detailed Analysis, Data Manager) and navigation.
- `styles.css` – responsive styling using the colour scheme and typography specified in the thesis.
- `scripts.js` – all client‑side logic:
  - CSV loading using PapaParse
  - Routing between `#/dashboard`, `#/predict`, `#/history`, `#/analysis`, `#/data`
  - Per‑stock date ranges, next‑day prediction dates, and data‑age warnings
  - Charts using Chart.js (probability bars, history line chart, recent trend chart)
  - Simulated data‑manager workflow (upload, verify, clean, train) that mirrors the Python scripts.

### How to Run

1. From the project root (`thesis_model`), start a simple HTTP server so the browser can fetch the CSV files:

   ```bash
   cd ~/Desktop/thesis_model
   python -m http.server 8000
   ```

2. Open the UI in your browser:

   - Navigate to `http://localhost:8000/ui/index.html`

3. Ensure the expected folders exist relative to the project root:

   - `results/` – contains `tomorrow_predictions.csv`, `model_summary.csv`, and per‑stock `[SYMBOL]_predictions.csv`
   - `data/cleaned/` – contains `all_stocks_cleaned.csv` and per‑stock cleaned files
   - `models/` – contains `[SYMBOL]_model.pkl` files (used conceptually; browser does not load them directly).

### Updating with New Data

- Regenerate predictions and cleaned datasets by running the Python scripts in the root environment:

  ```bash
  cd ~/Desktop/thesis_model
  source venv/bin/activate  # if using the virtual environment
  python scripts/verify_data.py
  python scripts/clean_data.py
  python scripts/train_models.py
  ```

- After new CSVs are written to `results/` and `data/cleaned/`, simply refresh the browser. The UI will:

  - Re-read `tomorrow_predictions.csv` to update tomorrow’s predictions and freshness warnings.
  - Re-read `model_summary.csv` to update average precision and per‑stock performance.
  - Re-read `all_stocks_cleaned.csv` to update data‑point counts and per‑stock date ranges.

### Notes

- The "Data Manager" page **simulates** upload / verify / clean / train steps in the browser and clearly tells the user to run the real Python scripts for actual processing.
- The "models last trained" timestamp is configured in `scripts.js` (`MODEL_TRAINED_AT` constant) so you can adjust it to the actual training time for your experiments.
- All dates shown (e.g. “Data available through”, “Predicting for”) are computed per stock from the real CSV data, not hard‑coded.

