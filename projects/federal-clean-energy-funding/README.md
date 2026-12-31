# Where Does Federal Clean Energy Money Go?

**CDS 301 Final Project | Spring 2025**

This project looked at how federal funding for clean energy was distributed throughout the United States. I used public contract data from USAspending.gov and state energy profiles from the U.S. Energy Information Administration to identify which states and organizations received the most funding and how those awards were distributed across project types.

## Data and methods

- Cleaned and grouped contract-award data by state, recipient and project category.
- Combined federal spending data with state-level energy profiles for context.
- Used Python and Excel for data preparation, and Tableau to create a choropleth map and other visualizations.

**Tools:** Python, pandas, Excel, Tableau.

![Original research poster](research-poster.png)

![Funding by state](funding-by-state-map.png)

## Visualizations and files

- [Tableau workbook](funding-choropleth.twb)
- [Top recipients](top-recipients.png)
- [State funding comparison](state-funding.png)
- [Funding flows (Sankey diagram)](funding-flow-sankey.png)
- [Funding over time](funding-over-time.png)

The workbook uses a local cleaned USAspending CSV and requires rebuilding its Tableau extract when opened on another computer. The original charts are included for review. The data show where contracts were awarded, but do not measure how much renewable energy capacity or emissions reductions resulted from those awards.

Data sources: [USAspending.gov](https://www.usaspending.gov/) and the [EIA State Energy Profiles](https://www.eia.gov/state/).
