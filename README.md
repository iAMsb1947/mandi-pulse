# MANDI PULSE

## BSC Framework of APMC Nagpur

**Made by Soham Biswas**

[View the live dashboard](https://iamsb1947.github.io/mandi-pulse/) · [Deployment and refresh history](https://github.com/iAMsb1947/mandi-pulse/actions)

An independent academic and agribusiness intelligence project that combines a field-based operational assessment of the Agricultural Produce Market Committee (APMC), Nagpur, with published wholesale market prices, national market benchmarking and a Balanced Scorecard (BSC) framework.

The objective is to connect market operations, financial performance, stakeholder services and digital transformation with practical data analytics.

## Project overview

The original 13-page *APMC Operational Assessment* examines market infrastructure, auction mechanisms, stakeholder participation, regulatory safeguards, operational challenges and strategic development. MANDI PULSE translates that research into an interactive, white-corporate-style website.

The dashboard separates three categories of information:

- **Official institutional figures:** Published Nagpur APMC statistics with their reporting periods.
- **Original field assessment:** Historical observations and claims preserved separately, without presenting them as independently verified market-wide totals.
- **Market intelligence:** Dated observations retrieved from external price and weather sources, subject to availability.

## Balanced Scorecard framework

| Perspective | Evaluation focus | Representative KPIs |
| --- | --- | --- |
| Financial | Economic sustainability | Turnover, income, expenditure, income less expenditure |
| Customer and stakeholders | Market accessibility and services | Farmers, traders, commission agents, farmer satisfaction |
| Internal business processes | Operational efficiency | Auction process, storage, weighing, throughput, settlement time |
| Learning and growth | Digital transformation | e-NAM adoption, digital payments, training, advisory systems |

KPIs without adequate measurements are identified as proposed or unavailable. The project does not assign unsupported numerical BSC performance scores.

## Dashboard features

- Institutional financial charts covering FY 2022–23 through FY 2024–25.
- Official stakeholder statistics, infrastructure and land allocation.
- Visual auction and price discovery process.
- Original field assessment compared with published institutional figures.
- Operational challenges, recommended measurement plan and four-quarter strategic roadmap.
- National wholesale price comparison across 17 configured markets.
- Commodity, variety, grade and market filters.
- Minimum, maximum and modal prices in INR per quintal.
- Price spread, report-to-report change and dated historical trends.
- Conditional three-day baseline price forecast.
- Nagpur temperature and relative humidity.
- Automatic data refresh with report dates, source attribution and feed coverage indicators.

## Market coverage

| State / territory | Configured market targets |
| --- | --- |
| Maharashtra | Nagpur, Pune, Lasalgaon, Vashi |
| Madhya Pradesh | Indore |
| Rajasthan | Kota |
| Karnataka | Bengaluru |
| Delhi | Azadpur |
| Gujarat | Rajkot, Gondal |
| Punjab | Ludhiana |
| Haryana | Karnal |
| Uttar Pradesh | Agra |
| Telangana | Bowenpally |
| Tamil Nadu | Koyambedu |
| West Bengal | Burdwan |
| Bihar | Patna |

These are configured retrieval targets, not a guarantee that every market publishes compatible records or that all 17 markets are currently reporting.

## Data sources

| Source | Purpose |
| --- | --- |
| [Nagpur APMC](https://apmcnagpur.in/en) | Institutional profile, published operational and financial statistics |
| [AGMARKNET / Government Open Data](https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi) | Official dated wholesale commodity price reports |
| [India API mandi mirror](https://api.dharun.dev/docs/mandi) | Secondary retrieval path when official records are unavailable |
| [Open-Meteo](https://open-meteo.com/) | Local weather model estimates |
| Original APMC Operational Assessment | Academic field observations, findings and recommendations |

Official AGMARKNET access requires a data.gov.in API key. The secondary mirror is not an official government endpoint and is subject to its own availability and response format. A successful website deployment does not establish that either price feed returned usable records.

## Analytical methodology

**Comparable market prices:** Cross-market comparisons use the same commodity, variety, grade and reporting date. The difference between highest and lowest modal price is a gross observed price spread, not an estimate of net arbitrage profit.

**Historical trends:** The pipeline retains up to 365 days of collected observations. Users can select 30-, 90-, 180- or 365-day windows. Coverage accumulates as records are retrieved; the archive is not a pre-populated year of history.

**Forecasting:** A three-day flat baseline using the mean of the seven most recent observations is displayed only when at least 14 distinct reporting days and sufficiently recent data are available. It is an indicative baseline, not a validated predictive model, confidence interval or guaranteed market outcome.

**Data quality:** The collector checks market aliases, date formats and price ordering (minimum ≤ modal ≤ maximum). Missing or unavailable readings are not replaced by simulated prices.

## Technology stack

- **Frontend:** HTML5, CSS3 and vanilla JavaScript
- **Visualizations:** Native SVG charts and CSS-based bars
- **Data engineering:** Python 3, JSON, REST APIs
- **Automation:** GitHub Actions
- **Hosting:** GitHub Pages (HTTPS)

## System architecture

```text
Official market API / secondary mirror
                |
      Python collection & validation
                |
    Dated JSON snapshot + retained history
                |
         GitHub Actions deployment
                |
          GitHub Pages website
                |
      Browser filters, charts & analysis

Open-Meteo API -----> Browser weather panel
```

## Repository structure

```text
mandi-pulse/
├── site/
│   ├── index.html             # Website and research sections
│   ├── app.js                 # Charts, filters, forecasting and refresh
│   └── data.json              # Initial data snapshot
├── scripts/
│   └── update.py              # Market retrieval and data validation
├── .github/
│   └── workflows/
│       └── pages.yml          # Scheduled refresh and deployment
└── README.md
```

## Automatic refresh

| Component | Configured interval |
| --- | --- |
| Market collection and Pages deployment | Every 30 minutes |
| Browser snapshot check | Every minute |
| Weather request | Every five minutes |
| IST clock | Every second |

Intervals are request and scheduling targets. GitHub Actions can delay scheduled jobs, and official daily market reports are not real-time auction tick data. The browser displays source report dates independently of refresh timestamps.

## Run locally

Clone the repository and start a local HTTP server from the project root:

```bash
git clone https://github.com/iAMsb1947/mandi-pulse.git
cd mandi-pulse
python -m http.server 8000 --directory site
```

Open `http://localhost:8000` in a browser. The repository's initial JSON may contain no market observations; run the data collection script to retrieve available reports.

```bash
python scripts/update.py
```

To enable official AGMARKNET retrieval locally, set the environment variable `MANDI_API_KEY` using a key obtained from data.gov.in. Do not commit API keys to the repository.

## GitHub Pages deployment

1. In repository **Settings → Pages**, select **GitHub Actions** as the source.
2. In **Settings → Secrets and variables → Actions**, optionally add the repository secret `MANDI_API_KEY` for official market retrieval.
3. In **Actions**, open **Refresh and publish Mandi Pulse** and run the workflow manually if necessary.
4. Open the public dashboard at [iamsb1947.github.io/mandi-pulse/](https://iamsb1947.github.io/mandi-pulse/).

Scheduled deployments also attempt to retrieve the previous published snapshot to retain historical observations. No API secret is exposed in the frontend.

## Limitations and future development

- Daily reported prices are not second-by-second auction quotes.
- Commodity arrivals and actual transaction volumes are not supplied by the current price pipeline.
- Coverage and historical continuity depend on external sources and market reporting.
- Forecasting is a simple baseline requiring additional validation before operational use.
- Field observations and official totals can differ by definition, coverage or reporting period.
- Future work: authenticated official feeds, verified arrival data, historical backfill, seasonal models, forecast backtesting, and measured BSC targets.

## Attribution

**Project:** BSC Framework of APMC Nagpur — MANDI PULSE  
**Creator credit:** Soham Biswas  
**Purpose:** Independent academic research, agricultural market intelligence and portfolio demonstration.

This project is not an official Nagpur APMC service. Data remain attributable to their respective publishers and are subject to applicable source terms. The website is provided for educational analysis, not as a substitute for verified market transactions or trading decisions.
