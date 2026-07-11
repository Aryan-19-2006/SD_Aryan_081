-- =============================================================
-- careersync — SQL Schema addendum (MODULE 15: Skill Assessment System)
-- Target: MySQL 8.0+ (InnoDB, utf8mb4)
-- Run after schema_module1.sql
-- =============================================================

CREATE TABLE IF NOT EXISTS skill_assessment (
    id                     BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    title                  VARCHAR(150)    NOT NULL,
    category               VARCHAR(20)     NOT NULL,
    description            TEXT            NULL,
    duration_minutes       INT UNSIGNED    NOT NULL DEFAULT 15,
    passing_score_percent  INT UNSIGNED    NOT NULL DEFAULT 50,
    is_active              TINYINT(1)      NOT NULL DEFAULT 1,
    created_at             DATETIME(6)     NOT NULL,
    CONSTRAINT chk_assessment_category CHECK (category IN ('PYTHON','JAVA','DBMS','APTITUDE'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS assessment_question (
    id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    assessment_id    BIGINT UNSIGNED NOT NULL,
    text             TEXT            NOT NULL,
    option_a         VARCHAR(255)    NOT NULL,
    option_b         VARCHAR(255)    NOT NULL,
    option_c         VARCHAR(255)    NOT NULL,
    option_d         VARCHAR(255)    NOT NULL,
    correct_option   CHAR(1)         NOT NULL,
    CONSTRAINT fk_question_assessment FOREIGN KEY (assessment_id) REFERENCES skill_assessment(id) ON DELETE CASCADE,
    CONSTRAINT chk_question_correct CHECK (correct_option IN ('A','B','C','D'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS assessment_result (
    id                BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id           BIGINT UNSIGNED NOT NULL,
    assessment_id     BIGINT UNSIGNED NOT NULL,
    correct_answers   INT UNSIGNED    NOT NULL,
    total_questions   INT UNSIGNED    NOT NULL,
    score_percent     DECIMAL(5,1)    NOT NULL,
    taken_at          DATETIME(6)     NOT NULL,
    CONSTRAINT fk_result_user FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE CASCADE,
    CONSTRAINT fk_result_assessment FOREIGN KEY (assessment_id) REFERENCES skill_assessment(id) ON DELETE CASCADE,
    INDEX idx_result_assessment_score (assessment_id, score_percent)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Ranking is computed at read time (ORDER BY score_percent DESC), not stored.
