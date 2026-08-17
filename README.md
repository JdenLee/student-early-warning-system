# Student Early Warning System

An end-to-end machine learning project that identifies students at risk of failing or withdrawing using only information available during the first 30 days of a course.

The project combines SQL-based feature engineering, machine learning, model evaluation, threshold analysis, error analysis, and an interactive Streamlit dashboard for student risk monitoring.

## Project Goal

Universities often identify struggling students only after poor outcomes have already occurred.

This project asks:

> Can students at risk of failing or withdrawing be identified using only data available within the first 30 days of a course?

The final system assigns each student a risk score and places them into Low, Moderate, High, or Critical risk tiers for intervention prioritization.

## Dataset

This project uses the Open University Learning Analytics Dataset (OULAD).

The dataset contains:

- student demographics
- course information
- assessment performance
- registration information
- virtual learning environment activity

The largest activity table contains more than 10 million student interaction records.

Raw OULAD files are not included in the GitHub repository because of their size.

## Data Pipeline

Raw OULAD CSVs were loaded into MySQL and aggregated into student-level Day-30 features.

Features include:

- total VLE clicks by Day 30
- active days
- clicks during the most recent 7 days
- days since last activity
- clicks during Days 0–15
- clicks during Days 16–30
- average assessment score
- assessments submitted
- late submissions
- previous module attempts
- demographic and academic characteristics

The final modeling dataset contains approximately 32,000 student-module-presentation observations.

## Preventing Data Leakage

Only information available on or before Day 30 is used as a predictor.

Activity and assessment information occurring after Day 30 is intentionally excluded so the model does not use future information when predicting eventual outcomes.

## Target Variable

Students are classified as:

- `0` — Pass or Distinction
- `1` — Fail or Withdrawn

## Machine Learning Workflow

The workflow included:

1. SQL feature engineering
2. Exploratory data analysis
3. Missing-value handling
4. Categorical encoding
5. Numerical preprocessing
6. Train/test split
7. 5-fold cross-validation
8. Baseline model comparison
9. Hyperparameter tuning
10. Decision-threshold analysis
11. Error analysis
12. Feature importance
13. Final held-out test evaluation
14. Streamlit dashboard development

Models evaluated:

- Logistic Regression
- Random Forest
- XGBoost

## Final Model

The final selected model was a tuned Random Forest classifier.

Hyperparameters were optimized using RandomizedSearchCV with 5-fold cross-validation.

Because missing an at-risk student is especially costly in an early-warning system, recall was treated as an important evaluation metric.

A classification threshold of `0.40` was selected instead of the default `0.50`.

## Final Test Performance

| Metric | Score |
|---|---:|
| Accuracy | 0.738 |
| Precision | 0.722 |
| Recall | 0.819 |
| F1 Score | 0.767 |
| ROC-AUC | 0.836 |

The final model identified approximately 81.9% of students who ultimately failed or withdrew.

## Threshold Analysis

| Threshold | Precision | Recall | F1 |
|---:|---:|---:|---:|
| 0.30 | 0.641 | 0.911 | 0.752 |
| 0.35 | 0.678 | 0.868 | 0.761 |
| 0.40 | 0.715 | 0.818 | 0.763 |
| 0.45 | 0.754 | 0.765 | 0.759 |
| 0.50 | 0.795 | 0.713 | 0.751 |

The `0.40` threshold provides a balance between identifying more at-risk students and limiting false alerts.

## Error Analysis

False-negative analysis showed that some students who eventually failed or withdrew appeared relatively healthy during the first 30 days.

Compared with correctly identified at-risk students, false negatives had higher early engagement, more active days, more recent activity, stronger early assessment scores, and fewer late submissions.

This suggests that some later negative outcomes are not strongly visible during the first 30 days.

## Dashboard

The Streamlit dashboard provides:

- module and risk-level filters
- student risk scores
- High and Critical intervention lists
- module-level risk monitoring
- individual student profiles
- engagement and assessment indicators
- training-data-derived warning signals

## Technologies

- Python
- Pandas
- scikit-learn
- XGBoost
- Streamlit
- MySQL
- Matplotlib
- Joblib

## Running the Dashboard

Install dependencies:

```bash
pip install -r requirements.txt