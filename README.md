# Data Cleaning Automation Project

An end-to-end automated data cleaning and reporting pipeline for messy retail sales data. This project demonstrates how to ingest raw transactional data, standardize formats, repair inconsistencies, generate analytics charts, and export both markdown and PDF business reports with minimal manual effort.

## Project Overview

This repository provides a lightweight Python workflow that automates the most time-consuming parts of a data analytics pipeline:

- loading raw CSV data
- standardizing column names and formats
- cleaning currency, date, and quantity fields
- imputing missing values using context-aware logic
- removing duplicate records
- generating a styled Excel dashboard
- producing charts and final reports

The project is designed to be repeatable, modular, and easy to extend for real-world business data workflows.

## Features

- Automated dataset generation for testing and demonstration
- Structured cleaning pipeline with audit logging
- Handling of mixed date formats, currency strings, and inconsistent text
- Revenue feature engineering using quantity and unit price
- Excel export with a presentation-ready sales dashboard
- Visualization of category, region, and monthly revenue trends
- Markdown and PDF report generation
- Jupyter notebook walkthrough for interactive exploration

## Repository Structure

```text
data_cleaning_project/
├── data_cleaning.py                # Core automated cleaning pipeline
├── generate_dirty_data.py          # Creates realistic dirty sales data
├── generate_report.py              # Generates markdown and PDF reports
├── create_notebook.py              # Builds the notebook workflow
├── run_project.py                  # End-to-end execution entrypoint
├── data_cleaning_automation.ipynb  # Interactive notebook walkthrough
├── raw_sales_data.csv              # Raw generated dataset
├── cleaned_sales_data.csv          # Cleaned CSV output
├── cleaned_sales_data.xlsx         # Styled Excel dashboard output
├── report.md                       # Markdown analytical report
├── automated_report.pdf            # PDF business report
├── charts/                         # Visualization outputs
└── README.md                       # Project documentation
```

## Workflow

Run the complete automation pipeline with:

```bash
python run_project.py
```

This executes the following steps:

1. Generate raw dirty sales data
2. Create the notebook outline
3. Run the data cleaning pipeline
4. Create visualization charts
5. Export markdown and PDF reports
6. Execute the notebook in place

## Installation

Create and activate a virtual environment, then install the required dependencies:

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

```bash
pip install pandas numpy matplotlib seaborn openpyxl reportlab jupyter nbconvert
```

## Usage

### Run the full automation workflow

```bash
python run_project.py
```

### Inspect or modify the cleaning logic

```bash
python data_cleaning.py
```

### Open the notebook

```bash
jupyter notebook data_cleaning_automation.ipynb
```

## Outputs

The project generates the following artifacts:

- `cleaned_sales_data.csv` — cleaned and standardized transaction dataset
- `cleaned_sales_data.xlsx` — styled Excel workbook for reporting
- `charts/` — category, region, monthly trend, and histogram visualizations
- `report.md` — the markdown business report
- `automated_report.pdf` — final PDF output

## Example Use Cases

This project is useful for:

- retail analytics teams
- sales operations reporting
- data quality automation pipelines
- educational demonstrations of ETL and reporting flows

## Future Improvements

- Add a command-line interface for configurable input/output paths
- Integrate database ingestion from SQL sources
- Add monitoring and logging for production-style automation
- Extend charts with dashboards and interactive BI visuals

## License

This project is for educational and demonstration purposes.
