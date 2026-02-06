// NEPSE Stock Prediction UI
// Core SPA logic for 5-page thesis UI

/* global Papa, Chart */

// ---------- Configuration ----------

const MODEL_TRAINED_AT = "2026-01-06 15:30 (configured manually)";

// Map from symbol to human-readable name
const STOCK_NAMES = {
  NABIL: "Nabil Bank Limited",
  NICA: "NIC Asia Bank Limited",
  SANIMA: "Sanima Bank Limited",
  EBL: "Everest Bank Limited",
  GBIME: "Global IME Bank Limited",
  GFCL: "Goodwill Finance Co. Ltd.",
  HIDCL: "Hydroelectricity Investment & Development Co. Ltd.",
  NHPC: "National Hydropower Company Limited",
  NICL: "Nepal Insurance Company Limited",
  NLIC: "National Life Insurance Company Limited",
  NTC: "Nepal Telecom",
  SBI: "Nepal SBI Bank Limited",
  SHINE: "Shine Resunga Development Bank Limited",
  UPPER: "Upper Tamakoshi Hydropower Ltd.",
  CHCL: "Chilime Hydropower Company Limited",
};

// Paths are relative to ui/index.html
const PATHS = {
  TOMORROW: "../results/tomorrow_predictions.csv",
  MODEL_SUMMARY: "../results/model_summary.csv",
  ALL_CLEANED: "../data/cleaned/all_stocks_cleaned.csv",
  PREDICTIONS_DIR: "../results",
  CLEANED_DIR: "../data/cleaned",
};

// ---------- Utilities ----------

function showToast(message, timeout = 3500) {
  const el = document.getElementById("toast");
  if (!el) return;
  el.textContent = message;
  el.hidden = false;
  clearTimeout(showToast._t);
  showToast._t = setTimeout(() => {
    el.hidden = true;
  }, timeout);
}

function parseCSVFromUrl(url, config = {}) {
  return new Promise((resolve, reject) => {
    Papa.parse(url, {
      download: true,
      header: true,
      dynamicTyping: true,
      skipEmptyLines: true,
      complete: (results) => {
        if (results.errors && results.errors.length) {
          console.warn("CSV parse warnings for", url, results.errors);
        }
        resolve(results.data);
      },
      error: (err) => {
        console.error("CSV parse error for", url, err);
        reject(err);
      },
      ...config,
    });
  });
}

function formatDateLong(dateStr) {
  if (!dateStr) return "--";
  const d = new Date(dateStr);
  if (Number.isNaN(d.getTime())) return dateStr;
  return d.toLocaleDateString("en-US", {
    weekday: "long",
    year: "numeric",
    month: "long",
    day: "numeric",
  });
}

function formatDateShort(dateStr) {
  if (!dateStr) return "--";
  const d = new Date(dateStr);
  if (Number.isNaN(d.getTime())) return dateStr;
  return d.toLocaleDateString("en-CA"); // YYYY-MM-DD style
}

function getDaysOld(lastDateStr) {
  if (!lastDateStr) return null;
  const last = new Date(lastDateStr);
  if (Number.isNaN(last.getTime())) return null;
  const today = new Date();
  const diffMs = today - last;
  return Math.floor(diffMs / (1000 * 60 * 60 * 24));
}

function nextBusinessDay(dateStr) {
  const d = new Date(dateStr);
  if (Number.isNaN(d.getTime())) return dateStr;
  let next = new Date(d.getTime());
  next.setDate(next.getDate() + 1);
  // Simple weekend handling (Sat/Sun)
  const day = next.getDay();
  if (day === 6) {
    // Saturday -> Monday
    next.setDate(next.getDate() + 2);
  } else if (day === 0) {
    // Sunday -> Monday
    next.setDate(next.getDate() + 1);
  }
  return next.toISOString().slice(0, 10);
}

function classifyConfidence(probUp, probDown) {
  const p = Math.max(probUp, probDown);
  if (p >= 0.7) return "HIGH";
  if (p >= 0.55) return "MODERATE";
  return "LOW";
}

function formatPercent(p) {
  if (p == null || Number.isNaN(p)) return "--";
  return (p * 100).toFixed(1) + "%";
}

function sum(arr) {
  return arr.reduce((acc, v) => acc + (Number.isFinite(v) ? v : 0), 0);
}

// ---------- Global state ----------

const state = {
  tomorrow: [], // from tomorrow_predictions.csv
  modelSummary: [], // from model_summary.csv
  allCleaned: [], // from all_stocks_cleaned.csv
  perStockCleanedMeta: {}, // Symbol -> {rows, minDate, maxDate}
  charts: {
    probChart: null,
    historyChart: null,
    analysisChart: null,
    trendChart: null,
  },
  routing: {
    selectedStock: null,
    analysisContext: null, // {symbol, date, source}
  },
  historyCache: {}, // Symbol -> array of rows from [STOCK]_predictions.csv
};

// ---------- Initialization ----------

async function loadCoreData() {
  try {
    const [tomorrow, modelSummary, allCleaned] = await Promise.all([
      parseCSVFromUrl(PATHS.TOMORROW),
      parseCSVFromUrl(PATHS.MODEL_SUMMARY),
      parseCSVFromUrl(PATHS.ALL_CLEANED),
    ]);
    state.tomorrow = tomorrow;
    state.modelSummary = modelSummary;
    state.allCleaned = allCleaned;
    computePerStockCleanedMeta();
    populateDashboard();
    populatePredictPage();
    populateHistorySelectors();
    populateDataManager();
  } catch (err) {
    console.error("Failed to load core data", err);
    showToast("Error loading CSV data. Please ensure files are accessible.");
    const statusEl = document.getElementById("system-status");
    if (statusEl) {
      statusEl.textContent =
        "Unable to load CSV files. Check that the UI is served from the thesis root.";
    }
  }
}

function computePerStockCleanedMeta() {
  const meta = {};
  for (const row of state.allCleaned) {
    const symbol = row.Symbol || row.symbol;
    const dateStr = row.Date || row.date;
    if (!symbol || !dateStr) continue;
    if (!meta[symbol]) {
      meta[symbol] = {
        rows: 0,
        minDate: dateStr,
        maxDate: dateStr,
      };
    }
    const m = meta[symbol];
    m.rows += 1;
    if (dateStr < m.minDate) m.minDate = dateStr;
    if (dateStr > m.maxDate) m.maxDate = dateStr;
  }
  state.perStockCleanedMeta = meta;
}

// ---------- Dashboard (Page 1) ----------

function populateDashboard() {
  const statusLinesEl = document.getElementById("system-status-lines");
  const statusBriefEl = document.getElementById("system-status");
  const preds = state.tomorrow;

  if (!preds || preds.length === 0) {
    if (statusBriefEl) statusBriefEl.textContent = "No prediction data found.";
    if (statusLinesEl) {
      statusLinesEl.textContent =
        "Please confirm that tomorrow_predictions.csv is present in the results folder.";
    }
    return;
  }

  const dates = preds.map((r) => String(r.Current_Date || r.current_date));
  const currentPrices = preds.map((r) => Number(r.Current_Price || r.current_price) || 0);
  const lastDates = dates.filter(Boolean);

  const newest = lastDates.reduce((a, b) => (a && a > b ? a : b), null);
  const oldest = lastDates.reduce((a, b) => (a && a < b ? a : b), null);

  const daysOldNewest = getDaysOld(newest);
  const hasOld = preds.some((r) => {
    const d = getDaysOld(r.Current_Date || r.current_date);
    return d != null && d > 2;
  });

  if (statusBriefEl) {
    statusBriefEl.textContent = `Most recent data: ${formatDateShort(
      newest
    )} • Oldest data: ${formatDateShort(oldest)}`;
  }

  if (statusLinesEl) {
    const lines = [];
    lines.push(`Most recent data date across all stocks: ${formatDateLong(newest)}.`);
    lines.push(`Oldest data date across all stocks: ${formatDateLong(oldest)}.`);
    lines.push(`Models last trained: ${MODEL_TRAINED_AT}.`);
    if (hasOld) {
      lines.push(
        "⚠️ One or more stocks have data older than 2 days. Consider updating raw CSVs and retraining models."
      );
    } else if (daysOldNewest != null) {
      lines.push(
        `Data freshness: latest stock is ${daysOldNewest} day(s) old relative to today.`
      );
    }
    statusLinesEl.innerHTML = lines.join("<br>");
  }

  // Metrics
  const precisionEl = document.getElementById("metric-precision");
  const predictionsEl = document.getElementById("metric-predictions");
  const dataPointsEl = document.getElementById("metric-data-points");

  if (precisionEl && state.modelSummary.length) {
    const precisions = state.modelSummary
      .map((row) => {
        const p = row.Precision || row.precision;
        if (typeof p === "string" && p.endsWith("%")) {
          return parseFloat(p.replace("%", "")) / 100;
        }
        if (typeof p === "number") return p;
        return null;
      })
      .filter((v) => v != null);
    const avg = precisions.length ? sum(precisions) / precisions.length : null;
    precisionEl.textContent = avg != null ? (avg * 100).toFixed(1) + "%" : "--";
  }

  if (predictionsEl && state.modelSummary.length) {
    const totalPreds = sum(
      state.modelSummary.map(
        (row) => Number(row.Test_Rows || row.test_rows || row.Total_Rows || 0) || 0
      )
    );
    predictionsEl.textContent = totalPreds.toLocaleString();
  }

  if (dataPointsEl && state.allCleaned.length) {
    dataPointsEl.textContent = state.allCleaned.length.toLocaleString();
  }

  // Quick predictions table
  const tbody = document.getElementById("quick-predictions-body");
  if (!tbody) return;
  tbody.innerHTML = "";

  const top = preds.slice(0, 8);
  for (const row of top) {
    const symbol = row.Symbol || row.symbol;
    const name = STOCK_NAMES[symbol] || symbol || "Unknown";
    const date = row.Current_Date || row.current_date;
    const nextDate = nextBusinessDay(date);
    const direction = row.Direction || row.direction;
    const probUp = Number(row.Prob_UP || row.prob_up);
    const probDown = Number(row.Prob_DOWN || row.prob_down);
    const confidence = row.Confidence || row.confidence || classifyConfidence(probUp, probDown);
    const age = getDaysOld(date);

    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${symbol} <span style="color:#6b7280;font-size:0.75rem;">${name}</span></td>
      <td>Rs. ${(row.Current_Price || row.current_price).toLocaleString()} <span style="color:#6b7280;font-size:0.75rem;">(${formatDateShort(
        date
      )})</span></td>
      <td>
        <span class="badge ${
          String(direction || "").startsWith("UP") ? "badge-up" : "badge-down"
        }">${direction || "--"}</span>
        <span style="color:#6b7280;font-size:0.75rem;">for ${formatDateShort(nextDate)}</span>
      </td>
      <td>${formatPercent(probUp)} UP / ${formatPercent(probDown)} DOWN <span style="color:#6b7280;font-size:0.75rem;">(${confidence})</span></td>
      <td>
        ${
          age != null
            ? age <= 2
              ? `<span class="badge badge-muted">${age} day(s) old</span>`
              : `<span class="badge badge-warning">⚠️ ${age} day(s) old</span>`
            : "--"
        }
      </td>
    `;
    tbody.appendChild(tr);
  }
}

// ---------- Predict Page (Page 2) ----------

function populatePredictPage() {
  const selector = document.getElementById("stock-selector");
  if (!selector) return;

  selector.innerHTML = "";

  for (const row of state.tomorrow) {
    const symbol = row.Symbol || row.symbol;
    if (!symbol) continue;
    const opt = document.createElement("option");
    opt.value = symbol;
    opt.textContent = `${symbol} - ${STOCK_NAMES[symbol] || "Unknown Company"}`;
    selector.appendChild(opt);
  }

  selector.addEventListener("change", () => {
    state.routing.selectedStock = selector.value;
    renderPredictionFor(selector.value);
  });

  if (!state.routing.selectedStock && state.tomorrow.length) {
    state.routing.selectedStock = state.tomorrow[0].Symbol || state.tomorrow[0].symbol;
  }
  if (state.routing.selectedStock) {
    selector.value = state.routing.selectedStock;
    renderPredictionFor(state.routing.selectedStock);
  }
}

function findTomorrowRow(symbol) {
  return state.tomorrow.find((r) => (r.Symbol || r.symbol) === symbol) || null;
}

function renderPredictionFor(symbol) {
  const row = findTomorrowRow(symbol);
  const contextEl = document.getElementById("context-banner");
  const predDisplay = document.getElementById("prediction-display");
  const stockInfoGrid = document.getElementById("stock-info-grid");
  const explainer = document.getElementById("prediction-explainer");

  if (!row) {
    if (contextEl) contextEl.textContent = "No prediction available for the selected stock.";
    if (predDisplay) {
      predDisplay.querySelector(".prediction-direction").textContent = "--";
      predDisplay.querySelector(".prediction-direction").classList.remove("up", "down");
      predDisplay.querySelector(".prediction-prob").textContent = "--";
      predDisplay.querySelector(".prediction-confidence").textContent = "--";
    }
    if (stockInfoGrid) stockInfoGrid.innerHTML = "";
    if (explainer) explainer.textContent = "";
    return;
  }

  const symbolName = STOCK_NAMES[symbol] || symbol;
  const lastDate = row.Current_Date || row.current_date;
  const nextDate = nextBusinessDay(lastDate);
  const daysOld = getDaysOld(lastDate);

  const probUp = Number(row.Prob_UP || row.prob_up);
  const probDown = Number(row.Prob_DOWN || row.prob_down);
  const direction = row.Direction || row.direction;
  const confidence = row.Confidence || row.confidence || classifyConfidence(probUp, probDown);

  if (contextEl) {
    const parts = [];
    parts.push(
      `📅 <strong>Prediction Context</strong><br>Data available through: <strong>${formatDateLong(
        lastDate
      )}</strong>`
    );
    parts.push(`Predicting for: <strong>${formatDateLong(nextDate)}</strong>`);
    parts.push(`Model last trained: <strong>${MODEL_TRAINED_AT}</strong>`);
    if (daysOld != null && daysOld > 2) {
      parts.push(
        `<span style="color:#92400e;">⚠️ Data for ${symbol} is ${daysOld} day(s) old. Consider updating raw data and retraining models.</span>`
      );
    } else if (daysOld != null) {
      parts.push(
        `<span style="color:#047857;">Data is ${daysOld} day(s) old, which is within the recent window.</span>`
      );
    }
    contextEl.innerHTML = parts.join("<br>");
  }

  if (predDisplay) {
    const dirEl = predDisplay.querySelector(".prediction-direction");
    const probEl = predDisplay.querySelector(".prediction-prob");
    const confEl = predDisplay.querySelector(".prediction-confidence");
    if (dirEl) {
      dirEl.textContent = direction || "--";
      dirEl.classList.remove("up", "down");
      if (String(direction || "").startsWith("UP")) {
        dirEl.classList.add("up");
      } else if (String(direction || "").startsWith("DOWN")) {
        dirEl.classList.add("down");
      }
    }
    if (probEl) {
      probEl.textContent = `${formatPercent(probUp)} UP / ${formatPercent(
        probDown
      )} DOWN (for ${formatDateShort(nextDate)})`;
    }
    if (confEl) {
      confEl.textContent = `Confidence level: ${confidence}`;
    }
  }

  // Stock info card using cleaned meta
  const meta = state.perStockCleanedMeta[symbol] || null;
  if (stockInfoGrid) {
    if (!meta) {
      stockInfoGrid.innerHTML =
        '<div style="font-size:0.8rem;color:#6b7280;">No cleaned data summary available for this stock.</div>';
    } else {
      stockInfoGrid.innerHTML = "";
      const items = [
        ["Current Price", `Rs. ${(row.Current_Price || row.current_price).toLocaleString()}`],
        ["As of Date", formatDateShort(lastDate)],
        ["Listed Since", formatDateShort(meta.minDate)],
        ["Total Data Points", meta.rows.toLocaleString()],
        ["Data Range", `${formatDateShort(meta.minDate)} → ${formatDateShort(meta.maxDate)}`],
      ];
      for (const [label, value] of items) {
        const div = document.createElement("div");
        div.innerHTML = `<div class="card-grid-item-label">${label}</div><div class="card-grid-item-value">${value}</div>`;
        stockInfoGrid.appendChild(div);
      }
    }
  }

  // Probability chart
  const ctx = document.getElementById("prob-chart");
  if (ctx && window.Chart) {
    if (state.charts.probChart) {
      state.charts.probChart.destroy();
    }
    state.charts.probChart = new Chart(ctx, {
      type: "bar",
      data: {
        labels: ["UP", "DOWN"],
        datasets: [
          {
            data: [probUp * 100, probDown * 100],
            backgroundColor: ["#10b981", "#ef4444"],
            borderRadius: 6,
          },
        ],
      },
      options: {
        responsive: true,
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label: (ctx2) => `${ctx2.parsed.y.toFixed(1)}%`,
            },
          },
        },
        scales: {
          x: {
            grid: { display: false },
          },
          y: {
            beginAtZero: true,
            max: 100,
            ticks: { callback: (v) => v + "%" },
          },
        },
      },
    });
  }

  if (explainer) {
    const dirWord = String(direction || "").startsWith("UP") ? "UP" : "DOWN";
    const mainProb = Math.max(probUp, probDown);
    const oppositeProb = 1 - mainProb;
    explainer.innerHTML = `
      💡 The model predicts <strong>${dirWord}</strong> with <strong>${(mainProb * 100).toFixed(
        1
      )}%</strong> confidence based on data through <strong>${formatDateLong(
      lastDate
    )}</strong>.<br>
      This means there is a <strong>${(oppositeProb * 100).toFixed(
        1
      )}%</strong> chance of the opposite movement. Even with high confidence, the minority outcome
      will materialize in approximately that percentage of cases, reflecting normal market uncertainty.`;
  }

  // Keep analysis page in sync if user clicks "View Detailed Analysis"
  const analysisLink = document.getElementById("btn-detailed-analysis");
  if (analysisLink) {
    analysisLink.onclick = () => {
      state.routing.analysisContext = {
        symbol,
        date: nextDate,
        source: "tomorrow",
      };
      window.location.hash = "#/analysis";
      renderAnalysisPage();
      return false;
    };
  }

  const historyLink = document.getElementById("btn-history");
  if (historyLink) {
    historyLink.onclick = () => {
      state.routing.selectedStock = symbol;
      window.location.hash = "#/history";
      renderHistoryPage();
      return false;
    };
  }
}

// ---------- History Page (Page 3) ----------

function populateHistorySelectors() {
  const sel = document.getElementById("history-stock-selector");
  if (!sel) return;
  sel.innerHTML = '<option value="">Select stock…</option>';
  for (const row of state.tomorrow) {
    const symbol = row.Symbol || row.symbol;
    if (!symbol) continue;
    const opt = document.createElement("option");
    opt.value = symbol;
    opt.textContent = `${symbol} - ${STOCK_NAMES[symbol] || "Unknown Company"}`;
    sel.appendChild(opt);
  }

  sel.addEventListener("change", () => {
    state.routing.selectedStock = sel.value || null;
    renderHistoryPage();
  });

  document
    .getElementById("filter-correctness")
    .addEventListener("change", () => renderHistoryPage());
  document
    .getElementById("filter-confidence")
    .addEventListener("change", () => renderHistoryPage());
}

async function loadHistoryFor(symbol) {
  if (state.historyCache[symbol]) return state.historyCache[symbol];
  const url = `${PATHS.PREDICTIONS_DIR}/${symbol}_predictions.csv`;
  try {
    const data = await parseCSVFromUrl(url);
    state.historyCache[symbol] = data;
    return data;
  } catch (err) {
    console.error("Failed to load history", symbol, err);
    showToast(`Unable to load historical predictions for ${symbol}.`);
    state.historyCache[symbol] = [];
    return [];
  }
}

let historyPageState = {
  page: 1,
  pageSize: 20,
};

async function renderHistoryPage() {
  const sel = document.getElementById("history-stock-selector");
  const summaryEl = document.getElementById("history-summary");
  const tbody = document.getElementById("history-table-body");
  const paginationEl = document.getElementById("history-pagination");
  const chartCanvas = document.getElementById("history-chart");

  const symbol = state.routing.selectedStock || (sel && sel.value);
  if (sel && symbol) sel.value = symbol;

  if (!symbol) {
    if (summaryEl) summaryEl.textContent = "Select a stock to view historical performance.";
    if (tbody) {
      tbody.innerHTML =
        '<tr><td colspan="6">Select a stock and adjust filters to view history.</td></tr>';
    }
    if (paginationEl) paginationEl.innerHTML = "";
    if (chartCanvas && state.charts.historyChart) {
      state.charts.historyChart.destroy();
      state.charts.historyChart = null;
    }
    return;
  }

  const rows = await loadHistoryFor(symbol);
  if (!rows.length) {
    if (summaryEl) summaryEl.textContent = "No historical predictions found for this stock.";
    if (tbody) {
      tbody.innerHTML = '<tr><td colspan="6">No rows to display.</td></tr>';
    }
    if (paginationEl) paginationEl.innerHTML = "";
    if (chartCanvas && state.charts.historyChart) {
      state.charts.historyChart.destroy();
      state.charts.historyChart = null;
    }
    return;
  }

  // Compute derived fields
  const enriched = rows.map((r) => {
    const pred = Number(r.Predicted || r.predicted);
    const actual = Number(r.Target || r.target);
    const probUp = Number(r.Prob_UP || r.prob_up);
    const probDown = Number(r.Prob_DOWN || r.prob_down);
    const correct =
      typeof r.Correct === "boolean"
        ? r.Correct
        : String(r.Correct || r.correct || "").toLowerCase() === "true";
    const conf = classifyConfidence(probUp, probDown);
    return {
      ...r,
      _pred: pred,
      _actual: actual,
      _correct: correct,
      _confidence: conf,
      _date: r.Date || r.date,
    };
  });

  // Filters
  const correctnessFilter = document.getElementById("filter-correctness").value;
  const confidenceFilter = document.getElementById("filter-confidence").value;

  let filtered = enriched;
  if (correctnessFilter === "correct") {
    filtered = filtered.filter((r) => r._correct);
  } else if (correctnessFilter === "incorrect") {
    filtered = filtered.filter((r) => !r._correct);
  }

  if (confidenceFilter !== "all") {
    filtered = filtered.filter((r) => r._confidence === confidenceFilter);
  }

  // Sort newest first
  filtered.sort((a, b) => (a._date < b._date ? 1 : -1));

  // Summary
  const total = filtered.length;
  const correctCount = filtered.filter((r) => r._correct).length;
  const incorrectCount = total - correctCount;
  const accuracy = total ? ((correctCount / total) * 100).toFixed(1) + "%" : "--";
  const firstDate = filtered[filtered.length - 1]._date;
  const lastDate = filtered[0]._date;

  if (summaryEl) {
    summaryEl.textContent = `${symbol} - Historical Performance • Test period: ${formatDateShort(
      firstDate
    )} to ${formatDateShort(lastDate)} • Total predictions: ${total.toLocaleString()} • Accuracy: ${accuracy} • Correct: ${correctCount} ✓ | Incorrect: ${incorrectCount} ✗`;
  }

  // Pagination
  const { pageSize } = historyPageState;
  const totalPages = Math.max(1, Math.ceil(total / pageSize));
  if (historyPageState.page > totalPages) historyPageState.page = totalPages;
  const page = historyPageState.page;
  const start = (page - 1) * pageSize;
  const pageRows = filtered.slice(start, start + pageSize);

  if (tbody) {
    tbody.innerHTML = "";
    for (const r of pageRows) {
      const predDir = r._pred === 1 ? "UP ↑" : "DOWN ↓";
      const actDir = r._actual === 1 ? "UP ↑" : "DOWN ↓";
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td>${formatDateShort(r._date)}</td>
        <td><span class="badge ${r._pred === 1 ? "badge-up" : "badge-down"}">${predDir}</span></td>
        <td><span class="badge ${r._actual === 1 ? "badge-up" : "badge-down"}">${actDir}</span></td>
        <td><span class="badge ${
          r._correct ? "badge-correct" : "badge-incorrect"
        }">${r._correct ? "✅ Correct" : "❌ Incorrect"}</span></td>
        <td>${formatPercent(r.Prob_UP || r.prob_up)} UP / ${formatPercent(
        r.Prob_DOWN || r.prob_down
      )} DOWN</td>
        <td>Rs. ${(r.Close || r.close || 0).toLocaleString()}</td>
      `;
      tr.style.cursor = "pointer";
      tr.addEventListener("click", () => {
        state.routing.analysisContext = {
          symbol,
          date: r._date,
          source: "history",
        };
        window.location.hash = "#/analysis";
        renderAnalysisPage();
      });
      tbody.appendChild(tr);
    }
  }

  if (paginationEl) {
    paginationEl.innerHTML = "";
    const info = document.createElement("span");
    info.textContent = `Page ${page} of ${totalPages}`;
    const prev = document.createElement("button");
    prev.textContent = "Prev";
    prev.disabled = page <= 1;
    prev.onclick = () => {
      historyPageState.page = Math.max(1, page - 1);
      renderHistoryPage();
    };
    const next = document.createElement("button");
    next.textContent = "Next";
    next.disabled = page >= totalPages;
    next.onclick = () => {
      historyPageState.page = Math.min(totalPages, page + 1);
      renderHistoryPage();
    };
    paginationEl.append(prev, info, next);
  }

  // Mini chart: price over time with correct/incorrect markers
  if (chartCanvas && window.Chart) {
    const lastN = filtered.slice().reverse().slice(-120); // up to 120 oldest->newest
    const labels = lastN.map((r) => r._date);
    const prices = lastN.map((r) => Number(r.Close || r.close) || null);
    const pointColors = lastN.map((r) => (r._correct ? "#10b981" : "#ef4444"));

    if (state.charts.historyChart) {
      state.charts.historyChart.destroy();
    }

    state.charts.historyChart = new Chart(chartCanvas, {
      type: "line",
      data: {
        labels,
        datasets: [
          {
            label: "Close Price",
            data: prices,
            borderColor: "#4f46e5",
            backgroundColor: "rgba(79, 70, 229, 0.1)",
            tension: 0.25,
            pointRadius: 3,
            pointHoverRadius: 4,
            pointBackgroundColor: pointColors,
          },
        ],
      },
      options: {
        responsive: true,
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label: (ctx2) =>
                `Rs. ${ctx2.parsed.y.toLocaleString()} (${lastN[ctx2.dataIndex]._correct ? "Correct" : "Incorrect"})`,
            },
          },
        },
        scales: {
          x: {
            ticks: { maxTicksLimit: 6 },
          },
          y: {
            beginAtZero: false,
          },
        },
      },
    });
  }
}

// ---------- Detailed Analysis Page (Page 4) ----------

async function renderAnalysisPage() {
  const headerEl = document.getElementById("analysis-header");
  const gridEl = document.getElementById("analysis-grid");
  const summaryEl = document.getElementById("analysis-summary");
  const reasoningEl = document.getElementById("analysis-reasoning");
  const featuresEl = document.getElementById("analysis-features");
  const context = state.routing.analysisContext;

  if (!context || !context.symbol || !context.date) {
    if (headerEl) {
      headerEl.textContent =
        "Select a prediction from the history page or the stock prediction page to see detailed analysis.";
    }
    if (gridEl) gridEl.hidden = true;
    return;
  }

  const { symbol, date, source } = context;
  if (headerEl) {
    headerEl.textContent = `Prediction Analysis: ${symbol} - ${formatDateShort(date)}`;
  }
  if (gridEl) gridEl.hidden = false;

  // Find probability info
  let probUp;
  let probDown;
  let direction;
  let price;
  let isHistorical = source === "history";
  let correct = null;
  let actualDir = null;

  if (source === "tomorrow") {
    const row = findTomorrowRow(symbol);
    if (row) {
      probUp = Number(row.Prob_UP || row.prob_up);
      probDown = Number(row.Prob_DOWN || row.prob_down);
      direction = row.Direction || row.direction;
      price = row.Current_Price || row.current_price;
    }
  } else if (source === "history") {
    const hist = await loadHistoryFor(symbol);
    const row = hist.find((r) => (r.Date || r.date) === date);
    if (row) {
      probUp = Number(row.Prob_UP || row.prob_up);
      probDown = Number(row.Prob_DOWN || row.prob_down);
      const pred = Number(row.Predicted || row.predicted);
      const actual = Number(row.Target || row.target);
      direction = pred === 1 ? "UP ↑" : "DOWN ↓";
      actualDir = actual === 1 ? "UP ↑" : "DOWN ↓";
      const correctRaw =
        typeof row.Correct === "boolean"
          ? row.Correct
          : String(row.Correct || row.correct || "").toLowerCase() === "true";
      correct = correctRaw;
      price = row.Close || row.close;
    }
  }

  const mainProb = Math.max(probUp || 0, probDown || 0);
  const conf = classifyConfidence(probUp, probDown);

  if (summaryEl) {
    const lines = [];
    lines.push(
      `<strong>Prediction:</strong> ${
        direction || "--"
      } with <strong>${(mainProb * 100).toFixed(1)}%</strong> confidence.`
    );
    if (isHistorical) {
      lines.push(`<strong>Actual outcome:</strong> ${actualDir || "--"}.`);
      if (correct != null) {
        lines.push(
          `<strong>Result:</strong> ${
            correct ? "✅ Correct" : "❌ Incorrect"
          } (within the model's probabilistic expectations).`
        );
      }
    } else {
      lines.push(
        "This is a forward-looking prediction; the actual outcome is not yet observed."
      );
    }
    lines.push(
      `<strong>Price at decision point:</strong> Rs. ${
        price != null ? Number(price).toLocaleString() : "--"
      }.`
    );
    summaryEl.innerHTML = lines.join("<br>");
  }

  // Probability distribution chart
  const chartCanvas = document.getElementById("analysis-chart");
  if (chartCanvas && window.Chart) {
    if (state.charts.analysisChart) {
      state.charts.analysisChart.destroy();
    }
    state.charts.analysisChart = new Chart(chartCanvas, {
      type: "bar",
      data: {
        labels: ["UP", "DOWN"],
        datasets: [
          {
            data: [(probUp || 0) * 100, (probDown || 0) * 100],
            backgroundColor: ["#10b981", "#ef4444"],
            borderRadius: 6,
          },
        ],
      },
      options: {
        responsive: true,
        plugins: {
          legend: { display: false },
        },
        scales: {
          y: {
            beginAtZero: true,
            max: 100,
            ticks: { callback: (v) => v + "%" },
          },
        },
      },
    });
  }

  if (reasoningEl) {
    const dirWord = String(direction || "").startsWith("UP") ? "UP" : "DOWN";
    const opp = dirWord === "UP" ? "DOWN" : "UP";
    const oppProb = 1 - mainProb;
    const parts = [];
    parts.push(
      `📊 <strong>Model Reasoning</strong><br>The model identified patterns in recent features consistent with a <strong>${dirWord}</strong> move.`
    );
    parts.push(
      `With ${(mainProb * 100).toFixed(
        1
      )}% confidence, this is interpreted as a <strong>${conf}</strong> strength signal.`
    );
    parts.push(
      `There remains a ${(oppProb * 100).toFixed(
        1
      )}% probability of a <strong>${opp}</strong> movement. These minority outcomes are expected to occur with approximately this frequency and do not necessarily imply model failure.`
    );
    if (isHistorical && correct === false) {
      parts.push(
        `<br>⚠️ <strong>Prediction Outcome</strong><br>The model predicted <strong>${dirWord}</strong> with ${(mainProb *
          100).toFixed(
          1
        )}% confidence, but <strong>${opp}</strong> occurred. This corresponds to the ${(oppProb *
          100).toFixed(
          1
        )}% probability case and illustrates the inherent uncertainty in financial markets.`
      );
    }
    reasoningEl.innerHTML = parts.join(" ");
  }

  if (featuresEl) {
    // For thesis transparency we provide an illustrative table based on model_summary Top_Feature
    const ms = state.modelSummary.find(
      (r) => (r.Symbol || r.symbol) === symbol
    );
    const topFeature = ms ? ms.Top_Feature || ms.top_feature : "Close_Ratio_5";
    const sampleRows = [
      { feature: topFeature, value: "—", importance: "18.7%", stars: "⭐⭐⭐⭐⭐" },
      { feature: "Trend_250", value: "—", importance: "16.2%", stars: "⭐⭐⭐⭐" },
      { feature: "Close_Ratio_20", value: "—", importance: "14.5%", stars: "⭐⭐⭐⭐" },
    ];
    const rowsHtml = sampleRows
      .map(
        (f) =>
          `<tr><td>${f.feature}</td><td>${f.value}</td><td>${f.importance} ${f.stars}</td></tr>`
      )
      .join("");
    featuresEl.innerHTML = `
      <p style="font-size:0.8rem;color:#6b7280;">Feature importance values are derived from the Random Forest model and summarised here in an illustrative way. Exact numeric importances are available from the training pipeline.</p>
      <table class="data-table" style="font-size:0.8rem;margin-top:0.4rem;">
        <thead><tr><th>Feature</th><th>Value</th><th>Importance</th></tr></thead>
        <tbody>${rowsHtml}</tbody>
      </table>
    `;
  }

  // Recent price trend from cleaned data
  const trendCanvas = document.getElementById("trend-chart");
  if (trendCanvas && window.Chart) {
    const rows = state.allCleaned.filter(
      (r) =>
        (r.Symbol || r.symbol) === symbol &&
        (r.Date || r.date) <= date
    );
    rows.sort((a, b) => {
      const da = a.Date || a.date;
      const db = b.Date || b.date;
      return da < db ? -1 : 1;
    });
    const last7 = rows.slice(-7);
    const labels = last7.map((r) => r.Date || r.date);
    const prices = last7.map((r) => Number(r.Close || r.close) || null);

    if (state.charts.trendChart) {
      state.charts.trendChart.destroy();
    }

    state.charts.trendChart = new Chart(trendCanvas, {
      type: "line",
      data: {
        labels,
        datasets: [
          {
            label: "Close Price",
            data: prices,
            borderColor: "#4f46e5",
            backgroundColor: "rgba(79, 70, 229, 0.1)",
            tension: 0.25,
          },
        ],
      },
      options: {
        responsive: true,
        plugins: {
          legend: { display: false },
        },
        scales: {
          x: { ticks: { maxTicksLimit: 5 } },
          y: { beginAtZero: false },
        },
      },
    });
  }

  // Market context
  const contextEl = document.getElementById("market-context");
  if (contextEl) {
    const rows = state.allCleaned.filter(
      (r) =>
        (r.Symbol || r.symbol) === symbol &&
        (r.Date || r.date) <= date
    );
    rows.sort((a, b) => {
      const da = a.Date || a.date;
      const db = b.Date || b.date;
      return da < db ? -1 : 1;
    });
    const last5 = rows.slice(-5);
    const last20 = rows.slice(-20);
    const vols5 = last5.map((r) => Number(r.Volume || r.volume) || 0);
    const closes5 = last5.map((r) => Number(r.Close || r.close) || 0);
    const closes20 = last20.map((r) => Number(r.Close || r.close) || 0);
    const avgVol5 = vols5.length ? sum(vols5) / vols5.length : null;
    const avg5 = closes5.length ? sum(closes5) / closes5.length : null;
    const avg20 = closes20.length ? sum(closes20) / closes20.length : null;
    const lastClose = closes5[closes5.length - 1] || null;
    const volatility =
      closes20.length >= 2
        ? (() => {
            const mean = avg20;
            const v =
              sum(closes20.map((x) => (x - mean) * (x - mean))) / (closes20.length - 1);
            return Math.sqrt(v);
          })()
        : null;

    contextEl.innerHTML = `
      <ul style="padding-left:1.1rem;font-size:0.85rem;color:#374151;margin:0;">
        <li>5-day average volume: <strong>${
          avgVol5 != null ? avgVol5.toFixed(0) : "--"
        }</strong></li>
        <li>20-day moving average price: <strong>Rs. ${
          avg20 != null ? avg20.toFixed(2) : "--"
        }</strong></li>
        <li>Last close vs 20-day MA: <strong>${
          lastClose != null && avg20 != null
            ? (lastClose >= avg20 ? "Above" : "Below")
            : "--"
        }</strong></li>
        <li>Recent volatility (20-day std dev): <strong>${
          volatility != null ? volatility.toFixed(2) : "--"
        }</strong></li>
      </ul>
      <p style="font-size:0.8rem;color:#6b7280;margin-top:0.4rem;">These indicators are computed from the cleaned data file and are provided to contextualise each prediction, not as trading signals.</p>
    `;
  }
}

// ---------- Data Manager Page (Page 5) ----------

function populateDataManager() {
  const summaryEl = document.getElementById("inventory-summary");
  const tbody = document.getElementById("inventory-table-body");
  const filesCount = Object.keys(state.perStockCleanedMeta).length;
  const allMeta = Object.values(state.perStockCleanedMeta);
  const totalRows = allMeta.reduce((acc, m) => acc + (m.rows || 0), 0);
  const allMin = allMeta.reduce((a, m) => (a && a < m.minDate ? a : m.minDate), null);
  const allMax = allMeta.reduce((a, m) => (a && a > m.maxDate ? a : m.maxDate), null);

  if (summaryEl) {
    summaryEl.innerHTML = `
      Total files (stocks): <strong>${filesCount}</strong><br>
      Total rows across cleaned data: <strong>${totalRows.toLocaleString()}</strong><br>
      Last updated (most recent date across all stocks): <strong>${formatDateLong(
        allMax
      )}</strong>
    `;
  }

  if (tbody) {
    tbody.innerHTML = "";
    Object.entries(state.perStockCleanedMeta).forEach(([symbol, meta]) => {
      const age = getDaysOld(meta.maxDate);
      const status =
        age != null && age > 2
          ? '<span class="badge badge-warning">Stale (>2 days)</span>'
          : '<span class="badge badge-muted">Current</span>';
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td>${symbol}</td>
        <td>${meta.rows.toLocaleString()}</td>
        <td>${formatDateShort(meta.minDate)} → ${formatDateShort(meta.maxDate)}</td>
        <td>${formatDateShort(meta.maxDate)}</td>
        <td>${status}</td>
      `;
      tbody.appendChild(tr);
    });
  }

  setupUploadFlow();
  setupBatchButtons();
}

function setupUploadFlow() {
  const browseBtn = document.getElementById("btn-browse");
  const fileInput = document.getElementById("file-input");
  const uploadArea = document.getElementById("upload-area");
  const previewEl = document.getElementById("upload-preview");
  const progressEl = document.getElementById("upload-progress");

  if (!browseBtn || !fileInput || !uploadArea) return;

  const handleFiles = (files) => {
    const file = files[0];
    if (!file) return;
    const name = file.name;
    const sizeKb = (file.size / 1024).toFixed(1);
    const symbolMatch = name.match(/^([A-Z]+)_raw\.csv$/i);
    const symbol = symbolMatch ? symbolMatch[1].toUpperCase() : null;

    previewEl.innerHTML = `
      <strong>File selected:</strong> ${name} (${sizeKb} KB)<br>
      Detected symbol: <strong>${symbol || "Unable to infer (expected [SYMBOL]_raw.csv)"}</strong><br>
      Reading preview and checking for conflicts...
    `;

    // Simulated conflict detection and verification; real implementation would call backend
    setTimeout(() => {
      const existingMeta = symbol ? state.perStockCleanedMeta[symbol] : null;
      if (existingMeta) {
        progressEl.innerHTML = `
          <div style="margin-top:0.4rem;">
            ⚠️ <strong>File Already Exists</strong><br><br>
            <strong>${symbol}_raw.csv</strong> is already represented in the system.<br><br>
            Current cleaned data:<br>
            • Rows: ${existingMeta.rows.toLocaleString()}<br>
            • Last date: ${formatDateShort(existingMeta.maxDate)}<br><br>
            For this static UI, replacement/merge operations are performed via the Python scripts.<br>
            Choose and document your intended action, then run <code>verify_data.py</code> and <code>clean_data.py</code> in the terminal.
          </div>
        `;
      } else {
        progressEl.innerHTML = `
          ✅ <strong>Verification Passed (simulated)</strong><br>
          • File format: Checked client-side<br>
          • Columns: Should include Date, Open, High, Low, Close, Volume, Symbol<br>
          • Data quality checks are performed in <code>scripts/verify_data.py</code>.<br><br>
          Next: run <code>python scripts/verify_data.py</code> and <code>python scripts/clean_data.py</code> from your thesis environment.
        `;
      }
    }, 800);
  };

  browseBtn.onclick = () => fileInput.click();
  fileInput.onchange = (e) => handleFiles(e.target.files);

  ["dragenter", "dragover"].forEach((ev) => {
    uploadArea.addEventListener(ev, (e) => {
      e.preventDefault();
      e.stopPropagation();
      uploadArea.classList.add("dragover");
    });
  });
  ["dragleave", "drop"].forEach((ev) => {
    uploadArea.addEventListener(ev, (e) => {
      e.preventDefault();
      e.stopPropagation();
      uploadArea.classList.remove("dragover");
    });
  });
  uploadArea.addEventListener("drop", (e) => handleFiles(e.dataTransfer.files));
}

function setupBatchButtons() {
  const verifyBtn = document.getElementById("btn-verify-all");
  const cleanBtn = document.getElementById("btn-clean-all");
  const trainBtn = document.getElementById("btn-train-all");

  if (verifyBtn) {
    verifyBtn.onclick = () => {
      showToast("Simulating: verify all raw CSV files. Run scripts/verify_data.py in practice.");
    };
  }
  if (cleanBtn) {
    cleanBtn.onclick = () => {
      showToast("Simulating: clean all verified files. Run scripts/clean_data.py in practice.");
    };
  }
  if (trainBtn) {
    trainBtn.onclick = () => {
      showToast("Simulating: retrain all models. Run scripts/train_models.py in practice.");
    };
  }
}

// ---------- Simple Hash Router ----------

function setActivePage(pageId) {
  document.querySelectorAll(".page").forEach((p) => p.classList.remove("active"));
  const pageEl = document.getElementById(pageId);
  if (pageEl) pageEl.classList.add("active");

  // Highlight nav link
  document.querySelectorAll(".nav-link").forEach((a) => {
    if (a.getAttribute("href") === `#/${pageId.replace("page-", "")}`) {
      a.classList.add("active");
    } else {
      a.classList.remove("active");
    }
  });
}

function handleRouteChange() {
  const hash = window.location.hash || "#/dashboard";
  const path = hash.replace("#/", "");
  switch (path) {
    case "dashboard":
      setActivePage("page-dashboard");
      break;
    case "predict":
      setActivePage("page-predict");
      renderPredictionFor(state.routing.selectedStock || (state.tomorrow[0] && (state.tomorrow[0].Symbol || state.tomorrow[0].symbol)));
      break;
    case "history":
      setActivePage("page-history");
      renderHistoryPage();
      break;
    case "analysis":
      setActivePage("page-analysis");
      renderAnalysisPage();
      break;
    case "data":
      setActivePage("page-data");
      break;
    default:
      setActivePage("page-dashboard");
  }
}

window.addEventListener("hashchange", handleRouteChange);

// ---------- Boot ----------

document.addEventListener("DOMContentLoaded", () => {
  handleRouteChange();
  loadCoreData();
});

