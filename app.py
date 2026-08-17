import streamlit as st
import pandas as pd
import joblib


# --------------------------------------------------
# PAGE SETUP
# --------------------------------------------------

st.set_page_config(
    page_title="Student Early Warning System",
    page_icon="🎓",
    layout="wide"
)

st.title("Student Early Warning System")
st.caption(
    "Day-30 student risk monitoring and intervention dashboard"
)


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_dashboard_data():

    advisor_view = pd.read_csv(
        "data/advisor_view.csv"
    )

    module_summary = pd.read_csv(
        "data/module_summary.csv",
        index_col=0
    )

    return advisor_view, module_summary


@st.cache_resource
def load_warning_thresholds():

    return joblib.load(
        "models/warning_thresholds.joblib"
    )


advisor_view, module_summary = load_dashboard_data()
warning_thresholds = load_warning_thresholds()


# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("Filters")


# Module filter

module_options = sorted(
    advisor_view["code_module"].unique()
)

selected_modules = st.sidebar.multiselect(
    "Module",
    options=module_options,
    default=module_options
)


# Risk-level filter

risk_options = [
    "High",
    "Critical"
]

selected_risk_levels = st.sidebar.multiselect(
    "Risk Level",
    options=risk_options,
    default=risk_options
)


# --------------------------------------------------
# FILTER DATA
# --------------------------------------------------

filtered_students = advisor_view[
    advisor_view["code_module"].isin(
        selected_modules
    )
    &
    advisor_view["risk_level"].isin(
        selected_risk_levels
    )
].copy()


# --------------------------------------------------
# SUMMARY METRICS
# --------------------------------------------------

# Calculate the total number of students in the
# currently selected modules using module_summary.

if len(selected_modules) > 0:

    total_students = int(
        module_summary.loc[
            module_summary.index.isin(
                selected_modules
            ),
            "total_students"
        ].sum()
    )

else:

    total_students = 0


students_displayed = len(
    filtered_students
)


critical_students = (
    filtered_students["risk_level"]
    == "Critical"
).sum()


if students_displayed > 0:

    average_risk = (
        filtered_students[
            "risk_probability"
        ].mean()
    )

else:

    average_risk = 0


col1, col2, col3, col4 = st.columns(4)


with col1:

    st.metric(
        "Students in Selected Modules",
        f"{total_students:,}"
    )


with col2:

    st.metric(
        "Students Displayed",
        f"{students_displayed:,}"
    )


with col3:

    st.metric(
        "Critical Risk",
        f"{critical_students:,}"
    )


with col4:

    st.metric(
        "Average Risk Score",
        f"{average_risk:.1%}"
    )


st.divider()


# --------------------------------------------------
# DASHBOARD CHARTS
# --------------------------------------------------

left_col, right_col = st.columns(2)


# --------------------------------------------------
# RISK LEVEL DISTRIBUTION
# --------------------------------------------------

with left_col:

    st.subheader(
        "Risk Level Distribution"
    )

    risk_counts = (
        filtered_students[
            "risk_level"
        ]
        .value_counts()
        .reindex(
            ["High", "Critical"],
            fill_value=0
        )
    )

    st.bar_chart(
        risk_counts
    )


# --------------------------------------------------
# RISK RATE BY MODULE
# --------------------------------------------------

with right_col:

    st.subheader(
        "Selected Risk-Level Rate by Module"
    )

    if len(selected_modules) > 0:

        # Number of students currently displayed
        # from each selected module.

        displayed_by_module = (
            filtered_students
            .groupby("code_module")
            .size()
            .reindex(
                selected_modules,
                fill_value=0
            )
        )


        # Total number of students in each module.

        total_by_module = (
            module_summary
            .reindex(
                selected_modules
            )["total_students"]
        )


        # Calculate the proportion of students
        # belonging to the currently selected
        # risk levels.

        module_risk_rate = (
            displayed_by_module
            / total_by_module
        ).fillna(0)


        module_chart = (
            module_risk_rate
            .sort_values(
                ascending=False
            )
            .to_frame(
                name="Risk Rate"
            )
        )


        st.bar_chart(
            module_chart
        )

    else:

        st.info(
            "Select at least one module "
            "to display module-level risk."
        )


st.divider()


# --------------------------------------------------
# PRIORITY STUDENTS
# --------------------------------------------------

st.subheader(
    "Priority Students"
)

st.caption(
    "Students are ordered from highest "
    "to lowest predicted risk."
)


priority_table = (
    filtered_students[
        [
            "id_student",
            "code_module",
            "code_presentation",
            "risk_probability",
            "risk_level",
            "clicks_by_day_30",
            "active_days_by_day_30",
            "clicks_last_7_days",
            "days_since_last_activity",
            "avg_score_by_day_30"
        ]
    ]
    .sort_values(
        "risk_probability",
        ascending=False
    )
)


st.dataframe(
    priority_table,
    use_container_width=True,
    hide_index=True,
    column_config={

        "risk_probability":
            st.column_config.ProgressColumn(
                "Risk Score",
                min_value=0,
                max_value=1,
                format="%.2f"
            ),

        "id_student":
            "Student ID",

        "code_module":
            "Module",

        "code_presentation":
            "Presentation",

        "risk_level":
            "Risk Level",

        "clicks_by_day_30":
            "Day-30 Clicks",

        "active_days_by_day_30":
            "Active Days",

        "clicks_last_7_days":
            "Recent Clicks",

        "days_since_last_activity":
            "Days Inactive",

        "avg_score_by_day_30":
            "Avg Score"
    }
)


# --------------------------------------------------
# INDIVIDUAL STUDENT PROFILE
# --------------------------------------------------

st.divider()

st.subheader(
    "Student Risk Profile"
)


if len(filtered_students) > 0:

    # A student ID alone may appear in multiple
    # module-presentations, so build a unique
    # label using all three identifiers.

    student_choices = (
        filtered_students
        .sort_values(
            "risk_probability",
            ascending=False
        )
        .copy()
    )


    student_choices[
        "student_label"
    ] = (

        student_choices[
            "id_student"
        ].astype(str)

        + " — "

        + student_choices[
            "code_module"
        ].astype(str)

        + " — "

        + student_choices[
            "code_presentation"
        ].astype(str)
    )


    selected_student_label = (
        st.selectbox(
            "Select Student",
            options=student_choices[
                "student_label"
            ].tolist()
        )
    )


    student = (
        student_choices[
            student_choices[
                "student_label"
            ]
            == selected_student_label
        ]
        .iloc[0]
    )


    # ----------------------------------------------
    # MAIN RISK SUMMARY
    # ----------------------------------------------

    col1, col2, col3, col4 = (
        st.columns(4)
    )


    with col1:

        st.metric(
            "Student ID",
            int(
                student[
                    "id_student"
                ]
            )
        )


    with col2:

        st.metric(
            "Risk Score",
            f"{student['risk_probability']:.1%}"
        )


    with col3:

        st.metric(
            "Risk Level",
            student[
                "risk_level"
            ]
        )


    with col4:

        st.metric(
            "Module",
            (
                f"{student['code_module']} "
                f"{student['code_presentation']}"
            )
        )


    # ----------------------------------------------
    # ENGAGEMENT INFORMATION
    # ----------------------------------------------

    st.markdown(
        "### Day-30 Engagement"
    )


    col1, col2, col3, col4 = (
        st.columns(4)
    )


    with col1:

        st.metric(
            "Total Clicks",
            int(
                student[
                    "clicks_by_day_30"
                ]
            )
        )


    with col2:

        st.metric(
            "Active Days",
            int(
                student[
                    "active_days_by_day_30"
                ]
            )
        )


    with col3:

        st.metric(
            "Recent Clicks",
            int(
                student[
                    "clicks_last_7_days"
                ]
            )
        )


    with col4:

        if pd.isna(
            student[
                "days_since_last_activity"
            ]
        ):

            days_inactive = (
                "No Activity"
            )

        else:

            days_inactive = int(
                student[
                    "days_since_last_activity"
                ]
            )


        st.metric(
            "Days Since Activity",
            days_inactive
        )


    # ----------------------------------------------
    # ASSESSMENT INFORMATION
    # ----------------------------------------------

    st.markdown(
        "### Assessment Performance"
    )


    col1, col2, col3 = (
        st.columns(3)
    )


    with col1:

        if pd.isna(
            student[
                "avg_score_by_day_30"
            ]
        ):

            score = "No Score"

        else:

            score = (
                f"{student['avg_score_by_day_30']:.1f}%"
            )


        st.metric(
            "Average Score",
            score
        )


    with col2:

        if pd.isna(
            student[
                "assessments_submitted_by_day_30"
            ]
        ):

            assessments = "N/A"

        else:

            assessments = int(
                student[
                    "assessments_submitted_by_day_30"
                ]
            )


        st.metric(
            "Assessments Submitted",
            assessments
        )


    with col3:

        if pd.isna(
            student[
                "late_submissions_by_day_30"
            ]
        ):

            late = "N/A"

        else:

            late = int(
                student[
                    "late_submissions_by_day_30"
                ]
            )


        st.metric(
            "Late Submissions",
            late
        )


    # ----------------------------------------------
    # BACKGROUND INFORMATION
    # ----------------------------------------------

    st.markdown(
        "### Student Background"
    )


    col1, col2, col3, col4, col5 = (
        st.columns(5)
    )


    with col1:

        st.metric(
            "Education",
            student[
                "highest_education"
            ]
        )


    with col2:

        if pd.isna(
            student[
                "imd_band"
            ]
        ):

            imd = "Unknown"

        else:

            imd = student[
                "imd_band"
            ]


        st.metric(
            "IMD Band",
            imd
        )


    with col3:

        st.metric(
            "Age Band",
            student[
                "age_band"
            ]
        )


    with col4:

        st.metric(
            "Studied Credits",
            int(
                student[
                    "studied_credits"
                ]
            )
        )


    with col5:

        st.metric(
            "Previous Attempts",
            int(
                student[
                    "num_of_prev_attempts"
                ]
            )
        )


    # ----------------------------------------------
    # SIGNALS REQUIRING ATTENTION
    # ----------------------------------------------

    st.markdown(
        "### Signals Requiring Attention"
    )


    risk_signals = []


    # ----------------------------------------------
    # NO VLE ACTIVITY
    # ----------------------------------------------

    if (
        student[
            "active_days_by_day_30"
        ]
        == 0
    ):

        risk_signals.append(
            "No recorded learning-platform "
            "activity during the first 30 days."
        )


    # ----------------------------------------------
    # NO RECENT ACTIVITY
    # ----------------------------------------------

    elif (
        student[
            "clicks_last_7_days"
        ]
        == 0
    ):

        risk_signals.append(
            "No recorded learning-platform "
            "activity during the most recent "
            "7 days."
        )


    # ----------------------------------------------
    # EXTENDED INACTIVITY
    # ----------------------------------------------

    if (
        not pd.isna(
            student[
                "days_since_last_activity"
            ]
        )
        and
        student[
            "days_since_last_activity"
        ]
        >= warning_thresholds[
            "inactive_days"
        ]
    ):

        risk_signals.append(
            f"No recorded activity for "
            f"{int(student['days_since_last_activity'])} "
            f"days. This is at or above the "
            f"training population's 75th "
            f"percentile for inactivity."
        )


    # ----------------------------------------------
    # LOW EARLY ASSESSMENT PERFORMANCE
    # ----------------------------------------------

    if (
        not pd.isna(
            student[
                "avg_score_by_day_30"
            ]
        )
        and
        student[
            "avg_score_by_day_30"
        ]
        <= warning_thresholds[
            "low_score"
        ]
    ):

        risk_signals.append(
            f"Early assessment average is "
            f"{student['avg_score_by_day_30']:.1f}%. "
            f"This is at or below the "
            f"training population's 25th "
            f"percentile."
        )


    # ----------------------------------------------
    # LATE SUBMISSIONS
    # ----------------------------------------------

    if (
        not pd.isna(
            student[
                "late_submissions_by_day_30"
            ]
        )
        and
        student[
            "late_submissions_by_day_30"
        ]
        > 0
    ):

        risk_signals.append(
            f"{int(student['late_submissions_by_day_30'])} "
            f"late submission(s) recorded "
            f"by Day 30."
        )


    # ----------------------------------------------
    # PREVIOUS MODULE ATTEMPTS
    # ----------------------------------------------

    if (
        student[
            "num_of_prev_attempts"
        ]
        > 0
    ):

        risk_signals.append(
            f"{int(student['num_of_prev_attempts'])} "
            f"previous attempt(s) at this module."
        )


    # ----------------------------------------------
    # DISPLAY SIGNALS
    # ----------------------------------------------

    if len(risk_signals) > 0:

        st.caption(
            "These are contextual warning "
            "signals, not causal explanations "
            "of the model prediction."
        )


        for signal in risk_signals:

            st.warning(
                signal
            )


    else:

        st.success(
            "No predefined behavioral or "
            "academic warning signals were identified."
        )


else:

    st.info(
        "No students match the selected filters."
    )