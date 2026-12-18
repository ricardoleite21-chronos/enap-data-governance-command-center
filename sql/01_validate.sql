-- Input is a source snapshot. Bad dates and numbers are retained for auditing.
CREATE TABLE assessment AS
WITH typed AS (
    SELECT
        e.*,
        try_cast(enrolled_at AS DATE) AS start_date,
        try_cast(updated_at AS DATE) AS update_date,
        try_cast(hours_completed AS INTEGER) AS hours,
        s.school_name,
        s.region,
        c.course_name,
        c.workload_hours,
        row_number() OVER (PARTITION BY enrollment_id ORDER BY row_id) AS occurrence
    FROM raw_enrollments e
    LEFT JOIN dim_school s USING (school_id)
    LEFT JOIN dim_course c USING (course_id)
)
SELECT *,
    coalesce(trim(enrollment_id) <> '' AND trim(student_id) <> ''
        AND trim(school_id) <> '' AND trim(course_id) <> ''
        AND trim(enrolled_at) <> '' AND trim(updated_at) <> ''
        AND trim(status) <> '' AND trim(hours_completed) <> '', false) AS required_ok,
    occurrence = 1 AS unique_ok,
    coalesce(regexp_full_match(enrollment_id, 'M[0-9]{6}')
        AND regexp_full_match(student_id, 'S[0-9]{6}'), false) AS id_ok,
    school_name IS NOT NULL AS school_ok,
    course_name IS NOT NULL AS course_ok,
    coalesce(status IN ('ACTIVE', 'COMPLETED', 'WITHDRAWN'), false) AS status_ok,
    coalesce(regexp_full_match(hours_completed, '[0-9]+')
        AND hours BETWEEN 0 AND workload_hours
        AND (status <> 'COMPLETED' OR hours = workload_hours), false) AS hours_ok,
    coalesce(regexp_full_match(enrolled_at, '[0-9]{4}-[0-9]{2}-[0-9]{2}')
        AND regexp_full_match(updated_at, '[0-9]{4}-[0-9]{2}-[0-9]{2}')
        AND start_date <= update_date AND update_date <= (SELECT as_of FROM snapshot), false) AS dates_ok,
    coalesce(date_diff('day', update_date, (SELECT as_of FROM snapshot)) BETWEEN 0 AND 30, false)
        AS fresh_ok
FROM typed;
