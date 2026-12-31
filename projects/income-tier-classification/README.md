# Income Tier Classification Using ACS PUMS Data

**CDS 303 Final Project | Summer 2025**

The goal of this project was to understand the relationship between demographic characteristics and income. I used 2023 American Community Survey Public Use Microdata (PUMS) to compare Logistic Regression and Decision Tree models for classifying records above or below $50,000 in annual personal income.

[![Original research poster](original-research-poster.png)](original-research-poster.pdf)

[Original research poster (PDF)](original-research-poster.pdf) | [Jupyter notebook](income-tier-analysis.ipynb)

## Methods

- Prepared the data by excluding records with missing values in the selected fields and creating a binary income target.
- Split the data into training and testing sets using an 80/20 stratified split.
- Compared the models using accuracy, precision, recall, F1 score, confusion matrices and ROC analysis.

**Tools:** Python, pandas, NumPy, scikit-learn, Matplotlib, Seaborn.

## Recorded results

| Model | Accuracy | High-income precision | High-income recall | High-income F1 |
|---|---:|---:|---:|---:|
| Logistic Regression | 76.7% | 61.1% | 39.1% | 47.7% |
| Decision Tree | 78.8% | 65.0% | 47.4% | 54.8% |

The decision tree had higher accuracy and recall than logistic regression. A majority-class baseline on the recorded 3,182,479 test records is approximately 72.9%.

The original poster is preserved as submitted. It describes household income and reports the decision tree at 78.7% accuracy, while the notebook uses the person-level `PINCP` field and records 78.8% in its final evaluation cells. The notebook uses different model settings across its cells. The table above reflects those recorded evaluation outputs.

[Logistic Regression confusion matrix](logistic-regression-confusion-matrix.png) | [Decision Tree confusion matrix](decision-tree-confusion-matrix.png) | [ROC curve](roc-curve.png) | [Decision tree visualization](decision-tree.png)

## Data and limitations

The notebook requires the source `ACSPUMS5Y2023.csv` file. It can be reviewed without the dataset, since its aggregate output is saved. See [Census PUMS data access](https://www.census.gov/programs-surveys/acs/microdata.html).

The original project was an exploratory study using demographic variables, including race. It was not designed for employment, lending, eligibility or other individual decisions. Survey weights, subgroup fairness, potential data leakage from scaling outside cross-validation folds, and generalization beyond the archived data would need further evaluation.
