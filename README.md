# Delivery Delay & Order Fulfillment Tracker

A beginner-friendly data analytics project built using **Excel, SQL (SQLite), and Python (pandas + Matplotlib)**. The project analyzes order fulfillment data, calculates delivery performance KPIs, and identifies delivery delays across regions, hubs, and routes.

## Project Structure

```text
Delivery-Delay-Tracker/
├── data/
│   └── orders.csv
├── sql/
│   ├── schema.sql
│   └── analysis_queries.sql
├── output/
├── generate_sample_data.py
├── analyze_orders.py
├── delivery_tracker.db
├── delivery_delay_dashboard.xlsx
└── requirements.txt
```

## Project Features

- Generates and analyzes 300 synthetic sample orders.
- Cleans order logs and handles date/time fields using Python.
- Calculates fulfillment time, delay hours, and on-time delivery status.
- Analyzes delivery performance across regions, hubs, and routes.
- Identifies common reasons for delayed deliveries.
- Generates summary reports and visualizations using Matplotlib.
- Provides an Excel dashboard with key performance indicators and charts.
- Uses SQLite for structured data storage and SQL-based analysis.

## Technologies Used

- **Python:** Data processing and analysis.
- **Pandas:** Data cleaning, transformation, and aggregation.
- **Matplotlib:** Data visualization.
- **SQL (SQLite):** Data storage and analytical queries.
- **Microsoft Excel:** KPI dashboard and reporting.

## 1. Python Setup and Execution

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install the required packages:

```bash
pip install -r requirements.txt
```

Run the analysis:

```bash
python analyze_orders.py
```

The script generates the following files inside the `output/` directory:

- `cleaned_orders.csv`
- KPI summary CSV
- Region and hub summary CSV files
- Delay reason summary CSV
- Delivery performance charts in PNG format

## 2. SQL Analysis

The project uses SQLite to store and analyze order information.

SQL files:

- `schema.sql`: Creates the orders table and the calculated metrics view.
- `analysis_queries.sql`: Contains queries for delivery KPIs, regional performance, hub performance, delay reasons, and routes.

The queries can be executed using **DB Browser for SQLite**.

The included `delivery_tracker.db` database contains the sample order data and is ready for querying.

## 3. Excel Dashboard

The Excel workbook contains the following sheets:

- **Dashboard:** Displays key delivery performance KPIs and charts.
- **Raw_Orders:** Contains the original order records and calculated fields.
- **Region_Summary:** Summarizes delivery performance by region.
- **Hub_Summary:** Compares performance across different hubs.
- **Delay_Reasons:** Shows the distribution of delivery delay reasons.

## 4. Key Performance Indicators

| KPI | Description |
|---|---|
| Total Orders | Total number of orders |
| Delivered Orders | Number of successfully delivered orders |
| On-Time Delivery Rate | Percentage of delivered orders completed within the promised time |
| Average Fulfillment Time | Average time taken from order creation to delivery |
| Delayed Orders | Number of orders delivered after the promised time |
| Delay Hours | Additional hours taken beyond the promised delivery time |

## 5. Calculation Logic

**Fulfillment Time:**

`Delivery Time - Order Time`

**Delay Hours:**

`MAX(0, Fulfillment Hours - Promised Hours)`

**On-Time Delivery Rate:**

`(On-Time Delivered Orders / Total Delivered Orders) × 100`

An order is considered delayed when its fulfillment time exceeds the promised delivery time.

## Dataset Information

The project uses a synthetic dataset containing 300 sample orders. It includes order timestamps, dispatch timestamps, delivery timestamps, order status, region, hub, route, promised delivery time, and delay reason.

The dataset is intended for demonstration and analysis purposes only and does not represent actual logistics company data.