BEGIN;

INSERT INTO analytics.analysis_run VALUES
    ('10000000-0000-0000-0000-000000000001', 0, 600000, 900000, 0),
    ('10000000-0000-0000-0000-000000000002', 0, 600000, 900000, 0);

INSERT INTO analytics.run_batch VALUES
    ('10000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000001'),
    ('10000000-0000-0000-0000-000000000001', '20000000-0000-0000-0000-000000000002'),
    ('10000000-0000-0000-0000-000000000002', '20000000-0000-0000-0000-000000000002');

INSERT INTO core.event
SELECT ('20000000-0000-0000-0000-00000000000' || batch)::uuid,
       row_id, uid, item, ts, kind, source, ratio, duration
FROM (VALUES
    (1, 1, 1, 1, 599999, 'listen', 0, 100, 180),
    (1, 2, 1, 1, 600001, 'listen', 0, 100, 180),
    (1, 3, 1, 2, 600000, 'listen', 0, 110, 180),
    (2, 1, 1, 2, 600000, 'listen', 0, 110, 180),
    (1, 4, 1, 2, 720960, 'listen', 0, 100, 180),
    (1, 5, 1, 3, 600000, 'listen', 0, 100, 180),
    (1, 6, 1, 3, 721000, 'listen', 0, 100, 180),
    (1, 7, 1, 4, 600000, 'listen', 1, 100, 180),
    (1, 8, 1, 4, 600000, 'listen', 1, 110, 180),
    (1, 9, 1, 5, 600001, 'listen', 0, NULL, 180),
    (1, 10, 1, 5, 600002, 'listen', 0, 100, 180),
    (1, 11, 1, 6, NULL, 'listen', 0, 100, 180),
    (1, 12, 1, 6, 600001, 'listen', 0, 100, 180),
    (1, 13, 1, 7, 899999, 'listen', 0, 100, 180),
    (1, 14, 1, 8, 81599, 'listen', 0, 10, 180),
    (1, 15, 1, 9, 81600, 'listen', 0, 10, 180),
    (1, 16, 1, 2, 600000, 'like', 0, NULL, NULL),
    (2, 2, 1, 2, 600000, 'like', 0, NULL, NULL),
    (1, 17, 1, 2, 600010, 'unlike', 0, NULL, NULL),
    (1, 18, 1, 2, 600010, 'dislike', 0, NULL, NULL),
    (1, 19, 1, 2, 600010, 'undislike', 0, NULL, NULL),
    (1, 20, 1, 10, 600000, 'listen', 0, 50, 119),
    (1, 21, 1, 11, 600000, 'listen', 0, 51, 240),
    (1, 22, 2, 205, 600000, 'listen', 1, 110, 180),
    (1, 23, 2, 206, 600000, 'listen', 1, 100, 180),
    (1, 24, 2, 206, 600001, 'listen', 1, 100, 180)
) AS sample(batch, row_id, uid, item, ts, kind, source, ratio, duration);

INSERT INTO core.event
SELECT '20000000-0000-0000-0000-000000000001', 100 + i, 2, 100 + i,
       599900, 'listen', 0, 0, 180
FROM generate_series(1, 30) AS fixture(i);

REFRESH MATERIALIZED VIEW bi.track_week_kpi_cache;

DO $checks$
DECLARE
    a CONSTANT uuid := '10000000-0000-0000-0000-000000000001';
    b CONSTANT uuid := '10000000-0000-0000-0000-000000000002';
BEGIN
    IF NOT EXISTS (SELECT 1 FROM analytics.first_listen WHERE analysis_run_id = a AND item_id = 2
                   AND n_raw_first_bin = 2 AND n_distinct_first_bin = 1 AND NOT is_eligible
                   AND is_eligible_after_dedup AND source_row = 3) THEN
        RAISE EXCEPTION 'Cross-batch exact duplicate or provenance';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM analytics.first_listen WHERE analysis_run_id = b AND item_id = 2
                   AND n_raw_first_bin = 1 AND is_eligible) THEN
        RAISE EXCEPTION 'Run isolation';
    END IF;
    IF (SELECT count(*) FROM analytics.first_listen WHERE analysis_run_id = a AND NOT is_eligible_after_dedup
        AND ((item_id = 4 AND exclusion_after_dedup = 'conflicting_first_bin')
          OR (item_id = 5 AND exclusion_after_dedup = 'invalid_ratio' AND source_time_bin = 600001)
          OR (item_id = 6 AND exclusion_after_dedup = 'undated_history'))) <> 3 THEN
        RAISE EXCEPTION 'Exclude ambiguous chronology, keep earliest invalid label';
    END IF;
    IF (SELECT count(*) FROM analytics.first_listen WHERE analysis_run_id = a
        AND ((item_id = 10 AND NOT is_listen_plus) OR (item_id = 11 AND is_listen_plus))) <> 2 THEN
        RAISE EXCEPTION 'Strict Listen+ threshold';
    END IF;
    IF (SELECT count(*) FROM analytics.user_listen_history_30d WHERE analysis_run_id = a
        AND source_time_bin = 600000 AND has_full_history_30d
        AND ((uid = 1 AND prior_listens_30d = 2 AND bins_since_previous_listen = 1)
          OR (uid = 2 AND prior_listens_30d = 30 AND bins_since_previous_listen = 100))) <> 2 THEN
        RAISE EXCEPTION 'History boundary or current-bin leakage';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM analytics.activity_by_source WHERE analysis_run_id = a
                   AND source = 'organic' AND activity_group = 'high' AND n_events = 2 AND n_users = 1) THEN
        RAISE EXCEPTION 'Activity source rollup';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM analytics.activity_gap WHERE analysis_run_id = a
                   AND contrast_pp IS NULL AND n_matched_users = 0) THEN
        RAISE EXCEPTION 'An incomplete activity comparison should be unknown';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM analytics.track_return_7d WHERE analysis_run_id = a AND item_id = 2
                   AND returned_7d AND NOT eligible_under_strict_policy)
       OR NOT EXISTS (SELECT 1 FROM analytics.track_return_7d WHERE analysis_run_id = a AND item_id = 3 AND NOT returned_7d)
       OR EXISTS (SELECT 1 FROM analytics.track_return_7d WHERE analysis_run_id = a AND item_id IN (1, 4, 5, 6, 7)) THEN
        RAISE EXCEPTION 'Return boundary, censoring or first-event eligibility';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM analytics.return_gap WHERE analysis_run_id = a
                   AND n_above_100 = 2 AND standardized_gap_pp = 0 AND strict_standardized_gap_pp = -100) THEN
        RAISE EXCEPTION 'Standardization across both sources';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM bi.track_week_kpi WHERE analysis_run_id = a AND item_id = 2
                   AND source = 'recommendation' AND week_key = 4 AND n_listens = 1 AND n_listen_plus = 1
                   AND n_like_events = 1 AND n_unlike_events = 1 AND like_event_balance = 0
                   AND n_dislike_events = 1 AND n_undislike_events = 1 AND NOT is_partial_week) THEN
        RAISE EXCEPTION 'Weekly counters, deduplication or reaction separation';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM bi.track_week_kpi WHERE analysis_run_id = a AND item_id = 7 AND is_partial_week)
       OR (SELECT count(*) FROM core.event) <> 56 THEN
        RAISE EXCEPTION 'Incomplete last week or attempt to modify input';
    END IF;
    IF EXISTS (SELECT * FROM bi.track_week_kpi EXCEPT SELECT * FROM bi.track_week_kpi_cache)
       OR EXISTS (SELECT * FROM bi.track_week_kpi_cache EXCEPT SELECT * FROM bi.track_week_kpi) THEN
        RAISE EXCEPTION 'Cached weekly aggregates differ from the live view';
    END IF;
END
$checks$;

ROLLBACK;
