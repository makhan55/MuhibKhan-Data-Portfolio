# Analysis of the U.S. Department of Education College Scorecard Dataset

**CDS 101 Final Project | Fall 2024**

I wanted to see whether there was a relationship between the percentage of Pell Grant recipients at a college and the median earnings of its graduates. Using the College Scorecard dataset, I explored whether institutions with larger proportions of lower-income students tended to have different graduate earnings outcomes.

## Data and methods

- Extracted and cleaned the variables for Pell Grant recipient share, median graduate earnings and institution type.
- Used descriptive statistics and visualizations to understand the data.
- Built a linear regression model and evaluated its fit using residual and Q-Q plots.

## Findings

The model explained 29.5% of the variation in median earnings between colleges and found a statistically significant negative association. A one-percentage-point increase in the proportion of Pell Grant recipients was associated with approximately $331 lower median earnings in the fitted model. Other factors contribute to earnings, and the relationship describes institutions rather than individual students.

**Tools:** R, R Markdown, tidyverse, infer, modelr, broom.

[Final report (PDF)](college-scorecard-report.pdf) | [R Markdown source](college-scorecard-analysis.Rmd)

To render the R Markdown file, use the original course dataset `college.rds` and the listed R packages. The report includes the original analysis and figures; its setup template was supplied by the course.

Data source: [U.S. Department of Education College Scorecard](https://collegescorecard.ed.gov/data/).
