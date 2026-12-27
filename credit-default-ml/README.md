# Credit Card Default Risk (Machine Learning)

Which credit card customers may miss their next payment? This project trains a model on 30,000 real customers, so a bank can contact risky customers early.

**Tools:** Python, Pandas, scikit-learn, Matplotlib, Jupyter

**Notebook:** [`credit_default_ml.ipynb`](credit_default_ml.ipynb)

## Results

| Question | Answer |
|---|---|
| What is the strongest warning sign? | Late payment. 14% of customers who were not late missed the next payment, against 69% of customers who were two months late |
| Does the model work on new customers? | Yes. Test ROC-AUC is 0.775 (0.5 is guessing) |
| Is it useful? | The 20% of customers with the highest risk include 50% of all defaulters |
| Is it better than a simple rule ("late last month")? | A little. With the same number of contacts, it finds 707 defaulters and the rule finds 667 |
| Does it find hidden risk? | Yes. Among customers who were not late, the riskiest 10% default twice as often as the average (31% against 14%) |

![Default rate by risk group](charts/03_default_by_risk_group.png)

## Models compared

5-fold cross-validation on the training data:

| Model | ROC-AUC | Average precision |
|---|---|---|
| Logistic Regression | 0.760 | 0.510 |
| **Random Forest (chosen)** | **0.785** | **0.559** |
| Gradient Boosting | 0.787 | 0.561 |

Random Forest and Gradient Boosting are almost equal. I chose Random Forest because it is easier to explain.

## Choices I made

- **No accuracy score.** Only 22% of customers defaulted, so a model that finds nobody is still 78% accurate. I used ROC-AUC and average precision.
- **No personal details.** I left out sex, education, marriage and age because using them can be unfair. The score changed by 0.001 or less.
- **Test data used once.** I compared the models on the training data and used the test data only for the final model.

![What the model uses most](charts/04_what_matters_most.png)

## Limits

- The data is from one bank in Taiwan in 2005. The model must be trained again before real use.
- About 45% of the highest-risk group paid on time, so a person should check before any strong action.

## How to run

```bash
pip install -r requirements.txt
jupyter notebook credit_default_ml.ipynb
```

## Data

Yeh, I. (2009). *Default of Credit Card Clients*. UCI Machine Learning Repository. https://doi.org/10.24432/C55S3H, licence CC BY 4.0. I saved the original Excel file as CSV and changed nothing else.

---
**Author:** Harshal More · Data Analyst · [LinkedIn](https://www.linkedin.com/in/harshal-more-data-analyst/)
