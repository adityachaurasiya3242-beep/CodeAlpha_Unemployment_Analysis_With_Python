# Unemployment Rate Analysis in India

## Project objective
Explore unemployment-rate data in India, study changes during the COVID-19 period, compare rural and urban observations, examine regional differences, and discuss possible policy implications.

## Project structure

```text
Unemployment_Analysis_Project/
├── data/
│   ├── Unemployment in India.csv
│   └── Unemployment_Rate_upto_11_2020.csv
├── src/
│   └── main.py
├── outputs/                 # created automatically when the program runs
├── requirements.txt
└── README.md
```

## Requirements
- Python 3.9 or later
- VS Code (recommended)
- pandas
- matplotlib

## Setup in VS Code

1. Extract/open this project folder in VS Code.
2. Open Terminal → New Terminal.
3. Create a virtual environment:

   Windows:
   ```bash
   py -m venv .venv
   .venv\Scripts\activate
   ```

   macOS/Linux:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

4. Install packages:
   ```bash
   python -m pip install -r requirements.txt
   ```

5. Run the project from the project root:
   ```bash
   python src/main.py
   ```

6. Open the `outputs` folder to see cleaned CSV files, summary tables and PNG charts.

## Analysis included
- Dataset inspection and missing-value cleaning
- Date parsing and numeric conversion
- Descriptive statistics
- Monthly unemployment trends
- Rural vs urban comparison (Dataset 1)
- Region-wise comparison (Dataset 2)
- Labour-force participation trend
- Descriptive comparison of Jan-Feb, Mar-May and Jun-Oct 2020
- Month-of-year averages, with a limitation warning about short time coverage

## Important interpretation notes
- Dataset 1 has 768 source rows, including 28 completely empty rows. The cleaned dataset contains 740 rows and covers May 2019 to June 2020.
- Dataset 2 has 267 rows, no missing values in the inspected columns, and covers January to October 2020.
- Dataset 1 includes an Area field (Rural/Urban); Dataset 2 includes region grouping and coordinates.
- The two datasets overlap in time but have different structures. The script analyzes them separately; it does not concatenate them.
- Monthly averages are unweighted means of the available observations. They should not be presented as official population-weighted national estimates.
- These observations show timing and association, not proof that COVID-19 alone caused the changes.
- The available data cover too little time to establish recurring annual seasonality. The month-of-year output is descriptive only.

## Suggested report structure
1. Introduction and objective
2. Dataset description
3. Tools and libraries
4. Data cleaning
5. Exploratory analysis
6. COVID-19 period comparison
7. Rural/urban and regional findings
8. Seasonal-pattern limitations
9. Policy recommendations
10. Conclusion and limitations

## Suggested GitHub description
Exploratory Python project analyzing unemployment trends in India using pandas and matplotlib, with a focus on the COVID-19 period, rural-urban differences, regional variation and policy insights.
