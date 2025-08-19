# Liquidity Dashboard CLI

A **Python CLI application** that monitors financial market liquidity by analyzing 7 key economic indicators from the Federal Reserve Economic Data (FRED) API. The tool computes a real-time Liquidity Score and provides actionable insights for financial analysis.

## 🚀 **Key Features**

- **Real-time Data Fetching**: Automated retrieval of economic indicators via FRED API
- **Statistical Analysis**: Z-score normalization and percentage change calculations
- **Liquidity Scoring**: Proprietary algorithm (0-100 scale) with traffic light indicators
- **Data Export**: CSV export functionality for further analysis
- **Error Handling**: Robust error management with graceful degradation
- **Modular Architecture**: Clean separation of concerns with layered design

## 🛠 **Technical Stack**

- **Python 3.11+** with type hints (PEP 484/526)
- **Pandas** for data manipulation and analysis
- **SciPy** for statistical calculations (z-scores)
- **Requests** with retry logic and timeout handling
- **Tabulate** for formatted console output
- **Environment-based configuration** with python-dotenv

## 📊 **Economic Indicators Monitored**

| Indicator | FRED ID | Type | Direction |
|-----------|---------|------|-----------|
| M2 Money Supply | M2SL | 3M Change | Positive |
| Bank Reserves | WRESBAL | 3M Change | Positive |
| NFCI (inverted) | NFCI | Level | Positive |
| Treasury General Account | WDTGAL | 3M Change | Negative |
| Reverse Repo | RRPONTSYD | Level | Negative |
| TED Spread | TEDRATE | Level | Negative |
| High-Yield OAS | BAMLH0A0HYM2 | Level | Negative |

## 🧮 **Liquidity Score Algorithm**

```
Score = clip(50 + 10 * Σ z_i, 0, 100)
```

**Traffic Light System:**
- 🟢 **Green (≥65)**: High liquidity conditions
- 🟡 **Yellow (50-64)**: Moderate liquidity conditions  
- 🔴 **Red (<50)**: Low liquidity conditions

## 🏗 **Architecture**

```
src/liqd/
├── config.py      # Environment configuration & API settings
├── fred_client.py # HTTP client with retry logic & data fetching
├── indicators.py  # Economic indicators catalog & metadata
├── compute.py     # Statistical calculations & scoring algorithm
└── cli.py         # Command-line interface & data presentation
```

## ⚡ **Quick Start**

1. **Setup Environment:**
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

2. **Configure API Key:**
```bash
cp .env.example .env
# Add your FRED API key to .env
# Get key from: https://fred.stlouisfed.org/docs/api/api_key.html
```

3. **Run Dashboard:**
```bash
python -m src.liqd.cli run --export snapshot.csv
```

## 📈 **Sample Output**

```
============================================================
🎯 LIQUIDITY SCORE
============================================================
Score: 50.00/100 🟡
Total Z-Score: 0.0000
Status: 🟡 MODERATE LIQUIDITY
============================================================

📋 INDICATOR DASHBOARD
====================================================================================================
+--------------------------------+----------------+---------------+---------------+--------+
| Indicator                      | Latest Value   | 1M Change %   | 3M Change %   | Sign   |
+================================+================+===============+===============+========+
| M2 Money Supply                | 22020.80       | 0.63          | 1.68          | +      |
| Bank Reserves                  | 3320.05        | -2.32         | 0.93          | +      |
| NFCI (inverted)                | -0.54          | 5.88          | 23.76         | +      |
| TGA (Treasury General Account) | 515469.00      | -20.84        | N/A           | -      |
| Reverse Repo                   | 38.24          | -82.46        | -62.82        | -      |
| TED Spread                     | 0.09           | -35.71        | 12.50         | -      |
| High-Yield OAS                 | 2.88           | 2.86          | -30.43        | -      |
+--------------------------------+----------------+---------------+---------------+--------+
```

## 🔧 **Development**

**Project Structure:**
```
liquidity_dashboard/
├── src/liqd/           # Source code
├── tests/              # Unit tests (planned)
├── requirements.txt    # Dependencies
├── .env.example        # Environment template
└── README.md          # Documentation
```

**Code Quality:**
- PEP 8 compliance
- Type hints throughout
- Comprehensive docstrings
- Error handling and logging
- Modular design patterns

## 🎯 **Future Enhancements**

- **Data Visualization**: Interactive charts and graphs
- **Real-time Monitoring**: Web dashboard with live updates
- **Historical Analysis**: Time series analysis and trends
- **Alert System**: Customizable liquidity alerts
- **API Integration**: REST API for external consumption
- **Automation**: Makefile for deployment and CI/CD

## 📝 **License**

MIT License - see LICENSE file for details

---

**Built with ❤️ using Python, Pandas, and FRED API** 