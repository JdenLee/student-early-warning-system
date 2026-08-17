# Student Early Warning System

A machine learning project that predicts whether a student is at risk of **failing or withdrawing** using only information available during the first 30 days of a course.

I built the project end-to-end, starting with raw Open University learning analytics data, using SQL to create student-level features, training and evaluating several classification models, and building a Streamlit dashboard for viewing and prioritizing at-risk students.

## Dashboard

![Student Early Warning System Dashboard](images/dashboard_overview.png)

The dashboard summarizes student risk across modules and provides a prioritized list of students who may benefit from intervention.

![Individual Student Risk Profile](images/student_profile.png)

Individual profiles provide the student's predicted risk alongside early engagement, assessment performance, background information, and contextual warning signals.

## Project Goal

The main question behind this project was:

> Can we identify students who are likely to fail or withdraw using only their first 30 days of activity?

The goal was not just to build a classifier, but to turn its predictions into something that could realistically help an advisor decide which students may need attention.

The final system gives each student a risk probability, assigns a risk level, and displays the results through an interactive dashboard.

---

## Dataset

I used the **Open University Learning Analytics Dataset (OULAD)**, which contains student demographics, course registrations, assessment results, and Virtual Learning Environment (VLE) activity.

The original data is split across several relational tables:

- `courses`
- `assessments`
- `studentAssessment`
- `studentInfo`
- `studentRegistration`
- `studentVle`
- `vle`

The largest table, `studentVle`, contains more than **10 million student activity records**.

The raw files are not included in this repository because of their size.

---

## Data & SQL Feature Engineering

I first loaded the raw OULAD data into MySQL and used SQL to turn the activity-level data into one row per student, module, and presentation.

The SQL pipeline is available in:

```text
sql/feature_engineering.sql
```

Features created from the first 30 days include:

**Engagement**
- total VLE clicks
- number of active days
- clicks during the last 7 days
- days since last activity
- clicks during Days 0–15
- clicks during Days 16–30

**Assessment performance**
- average assessment score
- assessments submitted
- late submissions

**Student information**
- highest education
- age band
- IMD band
- studied credits
- previous module attempts

The resulting modeling dataset contains roughly **32,000 student-module-presentation observations**.

---

## Avoiding Data Leakage

Since this is supposed to be a **Day-30 early warning system**, I made sure the predictors only contain information that would actually be known by Day 30.

For example, activity on Day 20 can be used, while activity on Day 70 cannot.

The student's eventual final result is only used to construct the target:

```text
0 = Pass or Distinction
1 = Fail or Withdrawn
```

This prevents the model from using future information to make an early prediction.

---

## Modeling Process

After creating the dataset, I moved into Python for preprocessing and modeling.

The workflow included:

1. Exploratory analysis
2. Train/test split
3. Missing-value handling
4. Numerical and categorical preprocessing
5. scikit-learn pipelines
6. 5-fold cross-validation
7. Model comparison
8. Hyperparameter tuning
9. Classification-threshold analysis
10. Error analysis
11. Feature importance
12. Final held-out test evaluation

I compared:

- Logistic Regression
- Random Forest
- XGBoost

The final model was a **tuned Random Forest**.

Preprocessing and modeling were kept inside scikit-learn pipelines so that transformations were learned from the appropriate training data during cross-validation rather than from the full dataset.

---

## Hyperparameter Tuning

I used `RandomizedSearchCV` with **5-fold cross-validation** to search different Random Forest configurations.

Parameters explored included tree depth, number of trees, minimum samples for splits and leaves, feature selection at each split, and class weighting.

This allowed model configurations to be compared across multiple validation folds instead of relying on one validation split.

---

## Classification Threshold

The default classification threshold is normally `0.50`, but that is not necessarily the best choice for an early warning system.

A false negative here means an at-risk student is **not flagged**, so I compared several thresholds:

| Threshold | Precision | Recall | F1 |
|---:|---:|---:|---:|
| 0.30 | 0.641 | 0.911 | 0.752 |
| 0.35 | 0.678 | 0.868 | 0.761 |
| **0.40** | **0.715** | **0.818** | **0.763** |
| 0.45 | 0.754 | 0.765 | 0.759 |
| 0.50 | 0.795 | 0.713 | 0.751 |

I selected **0.40** as the intervention threshold.

This sacrifices some precision in exchange for catching more students who eventually fail or withdraw.

---

## Final Results

The final Random Forest was evaluated once on the held-out test set.

| Metric | Score |
|---|---:|
| Accuracy | 0.738 |
| Precision | 0.722 |
| Recall | **0.819** |
| F1 | 0.767 |
| ROC-AUC | **0.836** |

At the selected threshold, the model identified about **81.9% of students who eventually failed or withdrew** in the test set.

---

## Error Analysis

I also looked at where the model failed rather than only reporting the final metrics.

One interesting result came from the false negatives: some students who eventually failed or withdrew actually looked fairly healthy during the first 30 days.

Compared with correctly identified at-risk students, these students often had:

- more VLE activity
- more active days
- more recent engagement
- higher early assessment scores
- fewer late submissions

This shows one limitation of a Day-30 system: not every student's eventual difficulties are visible that early.

The model should therefore be treated as a tool for prioritizing attention, not as a replacement for advisor judgment.

---

## Risk Scoring & Warning Signals

Instead of showing only `at risk` or `not at risk`, the dashboard uses the model's predicted probabilities to create risk levels:

```text
Low → Moderate → High → Critical
```

I also added contextual warning signals for individual students.

Some of these thresholds are based on the training data rather than arbitrary cutoffs. For example:

- **6+ inactive days** corresponds to the upper quartile of inactivity
- **60% or lower early assessment average** corresponds to the lower quartile of early scores
- zero recent VLE activity is shown as an engagement warning

These warnings provide additional context. They are not meant to be causal explanations of the Random Forest prediction.

---

## Streamlit Dashboard

The final predictions are displayed through an interactive Streamlit dashboard.

The dashboard allows an advisor to:

- filter by module
- filter by risk level
- view module-level risk
- see High and Critical risk students
- rank students by predicted risk
- open individual student profiles
- review engagement and assessment information
- view contextual warning signals

The goal was to turn the model output into something more useful than a CSV of predictions.

---

## Project Structure

```text
student-early-warning-system/
│
├── app.py
│
├── data/
│   ├── advisor_view.csv
│   ├── module_summary.csv
│   └── raw/                  # not tracked by Git
│
├── models/                   # model files not tracked by Git
│
├── notebooks/
│   └── ews_analysis.ipynb
│
├── sql/
│   └── feature_engineering.sql
│
├── README.md
├── requirements.txt
└── .gitignore
```

The complete machine learning analysis is in:

```text
notebooks/ews_analysis.ipynb
```

and the SQL feature engineering is in:

```text
sql/feature_engineering.sql
```

---

## Tools Used

**Data:** MySQL, SQL, Pandas, NumPy  
**Machine Learning:** scikit-learn, XGBoost  
**Model Development:** Pipelines, cross-validation, RandomizedSearchCV, threshold analysis  
**Visualization & App:** Matplotlib, Streamlit  
**Development:** Jupyter Notebook, Git, GitHub, Joblib

---

## Running the Dashboard

Install the required packages:

```bash
pip install -r requirements.txt
```

Then run:

```bash
streamlit run app.py
```

The original OULAD files are required to reproduce the entire data pipeline from scratch, but they are not stored in this repository because of their size.

---

## Limitations & Next Steps

There are several ways I would extend the project:

- probability calibration
- SHAP or another method for local model explanations
- subgroup/fairness evaluation
- additional early-warning time points
- tracking how a student's risk changes over time
- direct prediction from newly uploaded student data
- deployment of the Streamlit application

Most importantly, the model identifies **patterns associated with risk**, not causes of student outcomes. A high risk score should be used as a signal for further attention rather than as a definitive judgment about a student.