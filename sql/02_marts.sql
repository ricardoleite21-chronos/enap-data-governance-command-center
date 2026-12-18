CREATE TABLE fact_enrollment AS
SELECT a.enrollment_id, a.student_id, a.school_id, a.course_id,
       a.start_date AS enrolled_at, a.update_date AS updated_at, a.status, a.hours AS hours_completed,
       NOT a.fresh_ok AS freshness_warning
FROM assessment a
WHERE NOT EXISTS (
    SELECT 1 FROM violations v WHERE v.row_id = a.row_id AND v.severity = 'BLOCK'
);

CREATE TABLE mart_school AS
SELECT s.school_id, s.school_name, s.region,
       count(f.enrollment_id) AS accepted,
       count(*) FILTER (WHERE f.status = 'COMPLETED') AS completed,
       count(*) FILTER (WHERE f.freshness_warning) AS freshness_warnings,
       coalesce(sum(f.hours_completed), 0) AS total_hours,
       round(100.0 * count(*) FILTER (WHERE f.status = 'COMPLETED')
             / nullif(count(f.enrollment_id), 0), 2) AS completion_pct
FROM dim_school s LEFT JOIN fact_enrollment f USING (school_id)
GROUP BY s.school_id, s.school_name, s.region;

CREATE TABLE mart_region AS
SELECT region, sum(accepted)::BIGINT AS accepted, sum(completed)::BIGINT AS completed,
       sum(total_hours)::BIGINT AS total_hours,
       round(100.0 * sum(completed) / nullif(sum(accepted), 0), 2) AS completion_pct
FROM mart_school GROUP BY region;

CREATE TABLE quarantine AS
SELECT a.row_id, a.enrollment_id, a.school_id, count(v.rule_id) AS blocking_violations,
       string_agg(v.rule_id, ',' ORDER BY v.rule_id) AS rule_ids
FROM assessment a JOIN violations v ON a.row_id = v.row_id
WHERE v.severity = 'BLOCK'
GROUP BY a.row_id, a.enrollment_id, a.school_id;
