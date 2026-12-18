-- Run against output/governance.duckdb created by the pipeline.
-- Indicator by school; join follows dimensional model.
SELECT * FROM mart_school ORDER BY accepted DESC;
SELECT * FROM mart_region ORDER BY accepted DESC;
-- Most prevalent failures (row may violate multiple rules).
SELECT rule_id, severity, count(*) AS violations
FROM violations GROUP BY rule_id, severity ORDER BY violations DESC;
-- Reconciliation: input = accepted + quarantined.
SELECT (SELECT count(*) FROM raw_enrollments) AS raw_count,
       (SELECT count(*) FROM fact_enrollment) AS accepted,
       (SELECT count(*) FROM quarantine) AS quarantined;
-- Operational trace without student identifier.
SELECT row_id, enrollment_id, rule_ids FROM quarantine ORDER BY row_id;
