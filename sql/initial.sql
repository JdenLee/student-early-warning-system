--  
-- EARLY WARNING SYSTEM (EWS)
-- Day 30 Feature Engineering
--  

USE student_risk;


--  
-- 1. INITIAL VLE ENGAGEMENT EXPLORATION
--  

SELECT
    id_student,
    SUM(sum_click) AS clicks_by_day_30
FROM student_vle
WHERE date <= 30
GROUP BY id_student
LIMIT 10;


--  
-- 2. STUDENT ENGAGEMENT FEATURES AVAILABLE BY DAY 30
--  

SELECT
    code_module,
    code_presentation,
    id_student,
    SUM(sum_click) AS clicks_by_day_30,
    COUNT(DISTINCT date) AS active_days_by_day_30,
    SUM(
        CASE
            WHEN date BETWEEN 24 AND 30 THEN sum_click
            ELSE 0
        END
    ) AS clicks_last_7_days,
    30 - MAX(date) AS days_since_last_activity
FROM student_vle
WHERE date <= 30
GROUP BY
    code_module,
    code_presentation,
    id_student
LIMIT 10;


--  
-- 3. ADD ENGAGEMENT PERIOD FEATURES
--  

SELECT
    code_module,
    code_presentation,
    id_student,

    SUM(sum_click) AS clicks_by_day_30,

    COUNT(DISTINCT date) AS active_days_by_day_30,

    SUM(
        CASE
            WHEN date BETWEEN 24 AND 30 THEN sum_click
            ELSE 0
        END
    ) AS clicks_last_7_days,

    30 - MAX(date) AS days_since_last_activity,

    SUM(
        CASE
            WHEN date BETWEEN 0 AND 15 THEN sum_click
            ELSE 0
        END
    ) AS clicks_days_0_15,

    SUM(
        CASE
            WHEN date BETWEEN 16 AND 30 THEN sum_click
            ELSE 0
        END
    ) AS clicks_days_16_30

FROM student_vle

WHERE date <= 30

GROUP BY
    code_module,
    code_presentation,
    id_student

LIMIT 10;


--  
-- 4. CREATE VLE FEATURES TABLE
--  

CREATE TABLE vle_features AS

SELECT
    code_module,
    code_presentation,
    id_student,

    SUM(sum_click) AS clicks_by_day_30,

    COUNT(DISTINCT date) AS active_days_by_day_30,

    SUM(
        CASE
            WHEN date BETWEEN 24 AND 30 THEN sum_click
            ELSE 0
        END
    ) AS clicks_last_7_days,

    30 - MAX(date) AS days_since_last_activity,

    SUM(
        CASE
            WHEN date BETWEEN 0 AND 15 THEN sum_click
            ELSE 0
        END
    ) AS clicks_days_0_15,

    SUM(
        CASE
            WHEN date BETWEEN 16 AND 30 THEN sum_click
            ELSE 0
        END
    ) AS clicks_days_16_30

FROM student_vle

WHERE date <= 30

GROUP BY
    code_module,
    code_presentation,
    id_student;


-- Validate VLE features table

SELECT COUNT(*)
FROM vle_features;

SELECT *
FROM vle_features
LIMIT 10;


--  
-- 5. JOIN STUDENT ASSESSMENTS WITH ASSESSMENT INFORMATION
--  

SELECT
    sa.id_student,
    sa.id_assessment,
    sa.date_submitted,
    sa.score,
    a.code_module,
    a.code_presentation,
    a.assessment_type,
    a.date AS assessment_due_date,
    a.weight
FROM student_assessment AS sa

JOIN student_info AS si
    ON sa.id_student = si.id_student

JOIN assessments AS a
    ON sa.id_assessment = a.id_assessment
    AND si.code_module = a.code_module
    AND si.code_presentation = a.code_presentation

LIMIT 10;


--  
-- 6. ASSESSMENT FEATURES AVAILABLE BY DAY 30
--  

SELECT
    si.code_module,
    si.code_presentation,
    sa.id_student,

    AVG(sa.score) AS avg_score_by_day_30,

    COUNT(sa.id_assessment) AS assessments_submitted_by_day_30,

    SUM(
        CASE
            WHEN sa.date_submitted > a.date THEN 1
            ELSE 0
        END
    ) AS late_submissions_by_day_30

FROM student_assessment AS sa

JOIN student_info AS si
    ON sa.id_student = si.id_student

JOIN assessments AS a
    ON sa.id_assessment = a.id_assessment
    AND si.code_module = a.code_module
    AND si.code_presentation = a.code_presentation

WHERE a.date <= 30

GROUP BY
    si.code_module,
    si.code_presentation,
    sa.id_student

LIMIT 10;


--  
-- 7. CREATE ASSESSMENT FEATURES TABLE
--  

CREATE TABLE assessment_features AS

SELECT
    si.code_module,
    si.code_presentation,
    sa.id_student,

    AVG(sa.score) AS avg_score_by_day_30,

    COUNT(sa.id_assessment) AS assessments_submitted_by_day_30,

    SUM(
        CASE
            WHEN sa.date_submitted > a.date THEN 1
            ELSE 0
        END
    ) AS late_submissions_by_day_30

FROM student_assessment AS sa

JOIN student_info AS si
    ON sa.id_student = si.id_student

JOIN assessments AS a
    ON sa.id_assessment = a.id_assessment
    AND si.code_module = a.code_module
    AND si.code_presentation = a.code_presentation

WHERE a.date <= 30

GROUP BY
    si.code_module,
    si.code_presentation,
    sa.id_student;


-- Validate assessment features table

SELECT COUNT(*)
FROM assessment_features;

SELECT *
FROM assessment_features
LIMIT 10;


--  
-- 8. CREATE FINAL EWS DATASET
--  

CREATE TABLE ews_dataset AS

SELECT
    si.code_module,
    si.code_presentation,
    si.id_student,

    -- Student/background features
    si.highest_education,
    si.imd_band,
    si.age_band,
    si.num_of_prev_attempts,
    si.studied_credits,

    -- VLE engagement features
    vf.clicks_by_day_30,
    vf.active_days_by_day_30,
    vf.clicks_last_7_days,
    vf.days_since_last_activity,
    vf.clicks_days_0_15,
    vf.clicks_days_16_30,

    -- Assessment features
    af.avg_score_by_day_30,
    af.assessments_submitted_by_day_30,
    af.late_submissions_by_day_30,

    -- Target variable
    CASE
        WHEN si.final_result IN ('Fail', 'Withdrawn') THEN 1
        ELSE 0
    END AS at_risk

FROM student_info AS si

LEFT JOIN vle_features AS vf
    ON si.id_student = vf.id_student
    AND si.code_module = vf.code_module
    AND si.code_presentation = vf.code_presentation

LEFT JOIN assessment_features AS af
    ON si.id_student = af.id_student
    AND si.code_module = af.code_module
    AND si.code_presentation = af.code_presentation;


--  
-- 9. VALIDATE FINAL DATASET
--  

-- Check total number of rows

SELECT COUNT(*)
FROM ews_dataset;


-- Preview final dataset

SELECT *
FROM ews_dataset
LIMIT 10;


-- Check target variable distribution

SELECT
    at_risk,
    COUNT(*) AS students
FROM ews_dataset
GROUP BY at_risk;


--  
-- 10. CHECK MISSING VALUES
--  

SELECT
    SUM(highest_education IS NULL) AS missing_education,
    SUM(imd_band IS NULL) AS missing_imd,
    SUM(age_band IS NULL) AS missing_age,

    SUM(clicks_by_day_30 IS NULL) AS missing_clicks,
    SUM(active_days_by_day_30 IS NULL) AS missing_active_days,
    SUM(days_since_last_activity IS NULL) AS missing_last_activity,

    SUM(avg_score_by_day_30 IS NULL) AS missing_avg_score,
    SUM(assessments_submitted_by_day_30 IS NULL) AS missing_assessments,
    SUM(late_submissions_by_day_30 IS NULL) AS missing_late_submissions

FROM ews_dataset;

SELECT * FROM ews_dataset;