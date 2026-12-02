-- Milestone 7: additive reward ledgers. No historical rows are enrolled/backfilled.
-- Apply once, only after target approval. Fresh schema.sql includes this block.
ALTER TABLE training_sessions ADD CONSTRAINT training_sessions_session_user_key UNIQUE(session_id,user_id);
ALTER TABLE training_responses ADD CONSTRAINT training_responses_response_session_key UNIQUE(response_id,session_id);

CREATE TABLE gamification_sessions (
    session_id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(user_id),
    rules_version TEXT NOT NULL CHECK (length(trim(rules_version))>0),
    starting_budget INTEGER NOT NULL DEFAULT 100000 CHECK (starting_budget=100000),
    budget_remaining INTEGER NOT NULL DEFAULT 100000 CHECK (budget_remaining BETWEEN 0 AND starting_budget),
    response_points INTEGER NOT NULL DEFAULT 0 CHECK (response_points>=0),
    completion_bonus INTEGER NOT NULL DEFAULT 0 CHECK (completion_bonus IN (0,250)),
    answered_count INTEGER NOT NULL DEFAULT 0 CHECK (answered_count BETWEEN 0 AND 10),
    correct_count INTEGER NOT NULL DEFAULT 0 CHECK (correct_count BETWEEN 0 AND answered_count),
    correct_phishing INTEGER NOT NULL DEFAULT 0 CHECK (correct_phishing>=0),
    correct_legitimate INTEGER NOT NULL DEFAULT 0 CHECK (correct_legitimate>=0),
    current_streak INTEGER NOT NULL DEFAULT 0 CHECK (current_streak BETWEEN 0 AND correct_count),
    max_streak INTEGER NOT NULL DEFAULT 0 CHECK (max_streak BETWEEN current_streak AND correct_count),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMPTZ,
    FOREIGN KEY(session_id,user_id) REFERENCES training_sessions(session_id,user_id),
    UNIQUE(session_id,user_id),
    CHECK (correct_count=correct_phishing+correct_legitimate),
    CHECK (response_points=100*correct_count),
    CHECK ((completed_at IS NULL AND completion_bonus=0) OR
           (completed_at IS NOT NULL AND completion_bonus=250 AND answered_count=10))
);
CREATE INDEX ON gamification_sessions(user_id,completed_at,session_id);

CREATE TABLE gamification_responses (
    response_id INTEGER PRIMARY KEY,
    session_id INTEGER NOT NULL REFERENCES gamification_sessions(session_id),
    rules_version TEXT NOT NULL CHECK (length(trim(rules_version))>0),
    expected_classification INTEGER NOT NULL CHECK (expected_classification IN (0,1)),
    is_correct INTEGER NOT NULL CHECK (is_correct IN (0,1)),
    points INTEGER NOT NULL CHECK (points=100*is_correct),
    financial_loss INTEGER NOT NULL CHECK (financial_loss = CASE
        WHEN is_correct=1 THEN 0 WHEN expected_classification=1 THEN 10000 ELSE 2500 END),
    budget_before INTEGER NOT NULL CHECK (budget_before BETWEEN 0 AND 100000),
    budget_after INTEGER NOT NULL CHECK (budget_after BETWEEN 0 AND 100000),
    awarded_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(response_id,session_id) REFERENCES training_responses(response_id,session_id),
    CHECK (budget_after=budget_before-financial_loss)
);
CREATE INDEX ON gamification_responses(session_id);

CREATE TABLE learner_achievements (
    user_id INTEGER NOT NULL REFERENCES users(user_id),
    achievement_code TEXT NOT NULL CHECK (achievement_code IN
        ('first_defense','phishing_detective','trusted_inbox','perfect_defense',
         'sharp_eye','getting_stronger','dedicated_defender','corporate_guardian')),
    rules_version TEXT NOT NULL CHECK (length(trim(rules_version))>0),
    trigger_session_id INTEGER NOT NULL,
    earned_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY(user_id,achievement_code),
    FOREIGN KEY(trigger_session_id,user_id) REFERENCES gamification_sessions(session_id,user_id)
);
ALTER TABLE gamification_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE gamification_responses ENABLE ROW LEVEL SECURITY;
ALTER TABLE learner_achievements ENABLE ROW LEVEL SECURITY;
