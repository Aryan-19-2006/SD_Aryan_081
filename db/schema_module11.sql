-- =============================================================
-- careersync — SQL Schema addendum (MODULE 11: Job Recommendation System)
-- Target: MySQL 8.0+ (InnoDB, utf8mb4)
-- Run after schema_module1.sql and schema_module3.sql
-- =============================================================

CREATE TABLE IF NOT EXISTS recommendation (
    id            BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id       BIGINT UNSIGNED NOT NULL,
    job_id        BIGINT UNSIGNED NOT NULL,
    score         DECIMAL(5,1)    NOT NULL,
    generated_at  DATETIME(6)     NOT NULL,
    CONSTRAINT fk_recommendation_user FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE CASCADE,
    CONSTRAINT fk_recommendation_job  FOREIGN KEY (job_id)  REFERENCES job(id)  ON DELETE CASCADE,
    UNIQUE KEY uniq_user_job (user_id, job_id),
    INDEX idx_recommendation_user_score (user_id, score)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
