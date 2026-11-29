# Tourism in French Polynesia: overnight stays by market of origin
Decision maker : Head of tourism promotion
Which markets bring the most tourists, and how do stays change over time?

A little bit of context to start with: tourism is French Polynesia’s main source of revenue.

It is a sector with little diversity: the five main source countries (the U.S., Japan, France, Italy, and Australia) account for more than 80% of visitors.
Most overnight stays occur in hotels or guesthouses. Despite tourists’ generally positive satisfaction with French Polynesia, the destination suffers from the fact that tourists generally do not return.


1848 obervations and 6 variables. The dataset contains information on the number of tourists, tourist nights, and average length of stay in different regions over several months. 
To be clear, the Regions here stand for the origin region of the tourists, not the Polynesian regions where they come to stay.

## Dataset
- Données détaillées de fréquentation touristique mensuelles par région
- Source: data.gouv.fr, Institut de la statistique de la Polynésie française
- Licence : Open Data Commons Open Database License (ODbL)
- Period covered: 
- File: data/11201.csv (separator ";", encoding utf-8)

## Data cleaning
- Columns renamed to short names (see src/data_processing.py)
- Dates converted to real dates; invalid values would become empty
- Spaces removed from market names; duplicate rows removed
- No missing values found (check_quality function)

## Assumptions and limitations
- "Region" is the market of origin of tourists, not a place within Polynesia
- Overnight stays count only the accommodations covered by the producer
- The latest year is partial: comparisons use the same months for both years
- Weighted average stay is an approximation: the weights are the number of tourists
- The data does not show spending or visitor satisfaction

## KPIs
1. Total overnight stays (selected year)
2. Change vs previous year, same months (%)
3. Top origin market
4. Share of the top market (%)
5. Weighted average stay (days)

## Installation
```bash
pip install -r requirements.txt
```

## Launch
```bash
streamlit run app.py
```

## Project structure
- app.py : dashboard
- src/data_processing.py : loading and cleaning
- src/KPI.py : KPI calculations
- src/analysis.py : analysis helpers
- data/11201.csv : dataset

If any concerns, remark or question regarding this project, reach at ambre.berdery@efrei.net

Hope you'll like it! :)

