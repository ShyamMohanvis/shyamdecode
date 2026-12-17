-- Migration 0012: Retention-First Self-Learning Production System
-- Additive, reversible schema extending Decode Analytics Production (Cloudflare D1)
-- Preserves all existing orders, payments, settlements, metrics, feedback, and analytics_snapshots tables.

CREATE TABLE IF NOT EXISTS metric_dictionary (
  metric_key TEXT NOT NULL,
  platform TEXT NOT NULL CHECK(platform IN ('instagram','youtube','facebook','cross_platform')),
  version TEXT NOT NULL,
  unit TEXT NOT NULL,
  denominator TEXT NOT NULL,
  availability TEXT NOT NULL CHECK(availability IN ('AVAILABLE','PERMISSION_REQUIRED','UNAVAILABLE')),
  source_api TEXT NOT NULL,
  description TEXT NOT NULL,
  updated_at INTEGER NOT NULL,
  PRIMARY KEY (metric_key, platform, version)
);

CREATE TABLE IF NOT EXISTS reel_registry (
  reel_id TEXT PRIMARY KEY,
  episode_id TEXT NOT NULL,
  variant_id TEXT NOT NULL,
  account_handle TEXT NOT NULL,
  platform TEXT NOT NULL CHECK(platform IN ('instagram','youtube','facebook')),
  format TEXT NOT NULL CHECK(format IN ('tutorial','reveal','showcase')),
  media_id TEXT,
  publish_state TEXT NOT NULL CHECK(publish_state IN ('DRAFT','SCHEDULED','PUBLISHED','ARCHIVED')),
  video_sha256 TEXT NOT NULL,
  duration_seconds REAL NOT NULL,
  hook_type TEXT,
  cta_keyword TEXT,
  published_at INTEGER,
  created_at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_reel_registry_ep ON reel_registry(episode_id, variant_id);
CREATE UNIQUE INDEX IF NOT EXISTS idx_reel_registry_media ON reel_registry(platform, media_id) WHERE media_id IS NOT NULL;

CREATE TABLE IF NOT EXISTS retention_snapshots (
  snapshot_id TEXT PRIMARY KEY,
  reel_id TEXT NOT NULL,
  platform TEXT NOT NULL CHECK(platform IN ('instagram','youtube','facebook')),
  account_handle TEXT NOT NULL,
  age_cohort TEXT NOT NULL CHECK(age_cohort IN ('24h','72h','7d','30d')),
  observed_at INTEGER NOT NULL,
  reach INTEGER,
  views INTEGER,
  avg_watch_seconds REAL,
  total_watch_seconds REAL,
  avg_watch_fraction REAL,
  early_skip_rate REAL,
  completion_rate REAL,
  shares INTEGER,
  saves INTEGER,
  comments INTEGER,
  follows INTEGER,
  source_api TEXT NOT NULL,
  source_sha256 TEXT,
  is_provisional INTEGER NOT NULL DEFAULT 0,
  FOREIGN KEY (reel_id) REFERENCES reel_registry(reel_id)
);
CREATE INDEX IF NOT EXISTS idx_ret_snap_reel ON retention_snapshots(reel_id, age_cohort);

CREATE TABLE IF NOT EXISTS retention_curves (
  curve_id TEXT PRIMARY KEY,
  snapshot_id TEXT NOT NULL,
  reel_id TEXT NOT NULL,
  second_offset REAL NOT NULL,
  retention_pct REAL NOT NULL CHECK(retention_pct >= 0.0 AND retention_pct <= 200.0),
  replay_index REAL,
  source_api TEXT NOT NULL,
  FOREIGN KEY (snapshot_id) REFERENCES retention_snapshots(snapshot_id),
  FOREIGN KEY (reel_id) REFERENCES reel_registry(reel_id)
);
CREATE INDEX IF NOT EXISTS idx_ret_curve_snap ON retention_curves(snapshot_id, second_offset);

CREATE TABLE IF NOT EXISTS scene_analysis (
  analysis_id TEXT PRIMARY KEY,
  reel_id TEXT NOT NULL,
  scene_id TEXT NOT NULL,
  start_seconds REAL NOT NULL,
  end_seconds REAL NOT NULL,
  purpose TEXT NOT NULL,
  finding_type TEXT NOT NULL CHECK(finding_type IN ('OBSERVATION','HYPOTHESIS','CAUSAL_FINDING','PRODUCTION_DEFECT')),
  pattern_tag TEXT NOT NULL,
  retention_delta_pct REAL,
  evidence_note TEXT NOT NULL,
  created_at INTEGER NOT NULL,
  FOREIGN KEY (reel_id) REFERENCES reel_registry(reel_id)
);

CREATE TABLE IF NOT EXISTS hook_intelligence (
  hook_id TEXT PRIMARY KEY,
  episode_id TEXT NOT NULL,
  reel_id TEXT,
  hook_type TEXT NOT NULL,
  hook_text TEXT NOT NULL,
  opening_proof_seconds REAL,
  early_retention_3s REAL,
  verdict TEXT NOT NULL CHECK(verdict IN ('STRONG','WEAK','UNTESTED','REJECTED')),
  evidence_note TEXT NOT NULL,
  created_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS learning_memory (
  learning_id TEXT PRIMARY KEY,
  category TEXT NOT NULL CHECK(category IN (
    'hook_effectiveness','story_progression','proof_placement','curiosity',
    'practical_demonstrations','information_density','narration_speed','visual_pacing',
    'caption_readability','emotional_relevance','payoff_timing','cta_effectiveness','dm_fulfillment'
  )),
  version INTEGER NOT NULL DEFAULT 1,
  evidence_level TEXT NOT NULL CHECK(evidence_level IN (
    'L0_HYPOTHESIS','L1_OBSERVATION','L2_REPEATED_ASSOCIATION','L3_CONTROLLED_TEST','L4_REPLICATED_FINDING'
  )),
  applicable_formats TEXT NOT NULL,
  sample_size INTEGER NOT NULL DEFAULT 0,
  confidence REAL NOT NULL CHECK(confidence >= 0.0 AND confidence <= 1.0),
  supporting_evidence TEXT NOT NULL,
  contradicting_evidence TEXT NOT NULL,
  production_instruction TEXT NOT NULL,
  reviewer TEXT,
  updated_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS pre_script_briefs (
  brief_id TEXT PRIMARY KEY,
  episode_id TEXT NOT NULL,
  topic TEXT NOT NULL,
  format TEXT NOT NULL CHECK(format IN ('tutorial','reveal','showcase')),
  data_status TEXT NOT NULL CHECK(data_status IN ('AUDIENCE_BACKED','PROVISIONAL_NO_AUDIENCE_DATA')),
  comparable_episodes TEXT NOT NULL,
  repeat_rules TEXT NOT NULL,
  avoid_defects TEXT NOT NULL,
  test_hypothesis TEXT NOT NULL,
  evidence_sources TEXT NOT NULL,
  brief_json TEXT NOT NULL,
  created_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS script_benchmarks (
  benchmark_id TEXT PRIMARY KEY,
  brief_id TEXT NOT NULL,
  episode_id TEXT NOT NULL,
  candidate_label TEXT NOT NULL CHECK(candidate_label IN ('A_HISTORICAL','B_DEFECT_FIX','C_EXPERIMENT')),
  rubric_version TEXT NOT NULL,
  rubric_score INTEGER NOT NULL CHECK(rubric_score >= 0 AND rubric_score <= 100),
  selected INTEGER NOT NULL DEFAULT 0,
  rejected_reasons TEXT NOT NULL,
  script_sha256 TEXT NOT NULL,
  created_at INTEGER NOT NULL,
  FOREIGN KEY (brief_id) REFERENCES pre_script_briefs(brief_id)
);

CREATE TABLE IF NOT EXISTS attention_principles (
  principle_id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  adult_execution TEXT NOT NULL,
  qa_question TEXT NOT NULL,
  active INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS reel_benchmarks (
  run_id TEXT PRIMARY KEY,
  episode_id TEXT NOT NULL,
  baseline_sha256 TEXT NOT NULL,
  candidate_sha256 TEXT NOT NULL,
  policy_version TEXT NOT NULL,
  decision TEXT NOT NULL,
  duration_delta REAL,
  lufs_candidate REAL,
  true_peak_candidate REAL,
  max_cps_candidate REAL,
  low_change_delta REAL,
  created_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS defect_tracker (
  defect_id TEXT PRIMARY KEY,
  episode_id TEXT NOT NULL,
  gate_id TEXT NOT NULL,
  severity TEXT NOT NULL CHECK(severity IN ('CRITICAL','HIGH','MEDIUM','LOW')),
  status TEXT NOT NULL CHECK(status IN ('OPEN','REPAIRED','BLOCKED','WONT_FIX')),
  timecode TEXT NOT NULL,
  root_cause TEXT NOT NULL,
  evidence_path TEXT,
  updated_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS release_gates (
  gate_run_id TEXT PRIMARY KEY,
  episode_id TEXT NOT NULL,
  video_sha256 TEXT NOT NULL,
  policy_sha256 TEXT NOT NULL,
  engine_sha256 TEXT NOT NULL,
  release_status TEXT NOT NULL CHECK(release_status IN ('PASS','FAIL','BLOCKED')),
  unknown_checks TEXT NOT NULL,
  report_path TEXT NOT NULL,
  created_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS experiments (
  experiment_id TEXT PRIMARY KEY,
  episode_id TEXT NOT NULL,
  hypothesis TEXT NOT NULL,
  primary_variable TEXT NOT NULL,
  primary_metric TEXT NOT NULL,
  min_reach INTEGER NOT NULL DEFAULT 1000,
  window_hours INTEGER NOT NULL DEFAULT 72,
  variant_a_sha256 TEXT NOT NULL,
  variant_b_sha256 TEXT NOT NULL,
  decision TEXT NOT NULL CHECK(decision IN ('PLANNED','INSUFFICIENT_DATA','DESCRIPTIVE_IMPROVEMENT','TRADEOFF_OR_NO_IMPROVEMENT','INCONCLUSIVE')),
  created_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS report_archive (
  archive_id TEXT PRIMARY KEY,
  episode_id TEXT NOT NULL,
  report_type TEXT NOT NULL,
  artifact_path TEXT NOT NULL,
  artifact_sha256 TEXT NOT NULL,
  created_at INTEGER NOT NULL
);

-- Seed Metric Dictionary (Official API Capabilities)
INSERT OR IGNORE INTO metric_dictionary VALUES
('reach','instagram','1.0.0','accounts','unique_accounts_reached','PERMISSION_REQUIRED','ig_graph_insights','Instagram Reels unique reach (requires instagram_manage_insights)',1732732800),
('views','instagram','1.0.0','plays','total_reel_plays','PERMISSION_REQUIRED','ig_graph_insights','Instagram Reels plays/views (includes replays)',1732732800),
('avg_watch_seconds','instagram','1.0.0','seconds','total_watch_time / plays','PERMISSION_REQUIRED','ig_graph_insights','Average watch time per play',1732732800),
('retention_curve','instagram','1.0.0','pct','viewers_at_t / initial_viewers','UNAVAILABLE','ig_graph_insights','Second-by-second retention curve not exposed via standard IG Graph API',1732732800),
('shares','instagram','1.0.0','count','total_sends','PERMISSION_REQUIRED','ig_graph_insights','Instagram Reels shares/sends',1732732800),
('saves','instagram','1.0.0','count','total_saves','PERMISSION_REQUIRED','ig_graph_insights','Instagram Reels saves/bookmarks',1732732800),
('views','youtube','1.0.0','views','total_short_views','PERMISSION_REQUIRED','yt_analytics_v2','YouTube Shorts views',1732732800),
('avg_watch_fraction','youtube','1.0.0','ratio','averageViewPercentage / 100','PERMISSION_REQUIRED','yt_analytics_v2','Average percentage viewed (can exceed 1.0 on loops)',1732732800),
('retention_curve','youtube','1.0.0','pct','audienceWatchRatio * 100','PERMISSION_REQUIRED','yt_analytics_v2','Relative/absolute audience retention curve (elapsedVideoTimeRatio)',1732732800),
('views','facebook','1.0.0','views','total_3s_or_reel_views','PERMISSION_REQUIRED','fb_graph_insights','Facebook Reels views (requires read_insights)',1732732800);

-- Seed 26 CoComelon-Inspired Adult Tech Attention Principles
INSERT OR IGNORE INTO attention_principles VALUES
(1,'Familiarity','Consistent typography, Warm Cream/Red palette and recurring segment names','Recognizable without a logo?',1),
(2,'Relatable situations','Open with an actual viewer problem (manual tasks, coding, publishing)','Is the use case clear without context?',1),
(3,'Predictability','Repeating grammar: action, result, explanation','Can viewers follow the next step?',1),
(4,'Novelty within structure','Change content and composition while retaining brand','Does each change add information?',1),
(5,'Immediate orientation','Show real result and identify it within 0-3s','Can the viewer tell what the Reel is about?',1),
(6,'Curiosity','Question with a real answer shown shortly after','Is the loop resolved?',1),
(7,'Micro-payoffs','Show meaningful milestone/output after a step','Does each beat reward attention with understanding?',1),
(8,'Cause/effect','Visible click, run, status change, result','Can the viewer distinguish action from claim?',1),
(9,'Rhythm','Time transitions to spoken emphasis and real events','Does rhythm help rather than interrupt?',1),
(10,'Audio identity','Consistent subtle licensed sound palette; foreground speech','Is speech intelligible on phone?',1),
(11,'Repetition with variation','Repeat one key rule in different contexts, not identical slogans','Does repetition teach rather than pad?',1),
(12,'Clear protagonist','Viewer problem or tool/output is the protagonist; no avatar','What is the viewer trying to accomplish?',1),
(13,'Visual hierarchy','One primary focal point, one red accent, remove decorative noise','Can a muted viewer identify the subject?',1),
(14,'Signaling','Highlight actual control/field or result, not entire UI','Is attention guided to the right detail?',1),
(15,'Spatial alignment','Labels next to evidence, not disconnected legend','Can the viewer associate text with result?',1),
(16,'Temporal alignment','Show action when narration describes it','Do actual speech and picture agree?',1),
(17,'Segmentation','Divide complex task into sequential readable steps','Does each step have a completion condition?',1),
(18,'Cognitive restraint','No unnecessary scene changes, busy backgrounds, simultaneous text streams','Can viewers read proof without pausing?',1),
(19,'Emotional progression','Frustration -> discovery -> confident result','Is the emotional promise honest?',1),
(20,'Closure','Complete thought, useful recap and one resource CTA','Is the promise delivered even without commenting?',1),
(21,'Format variation','Tutorial, reveal, showcase use different pacing profiles','Is the format chosen for the story?',1),
(22,'Accessibility','Captions <=17 CPS, contrast, adequate holds, sound-off comprehension','Is content readable and safe at mobile size?',1),
(23,'Production consistency','Reusable components, evidence archive and scene contracts','Are regressions prevented across episodes?',1),
(24,'Observation and iteration','Independent reviewers, adult viewer comprehension and real Insights','Are failures documented and repaired?',1),
(25,'Distribution consistency','Consistent topic clusters and schedule based on actual audience data','Are publishing claims verified per platform?',1),
(26,'Trust','Distinguish demonstration, illustration, scheduled and published','Would a skeptical viewer understand limitations?',1);
