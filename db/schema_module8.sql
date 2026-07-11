-- =============================================================
-- careersync — SQL Schema addendum (MODULE 8: Company Reviews)
-- Target: MySQL 8.0+ (InnoDB, utf8mb4)
-- Run after schema_module1.sql
-- =============================================================

CREATE TABLE IF NOT EXISTS company_review (
    id            BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    recruiter_id  BIGINT UNSIGNED NOT NULL,
    reviewer_id   BIGINT UNSIGNED NOT NULL,
    rating        TINYINT UNSIGNED NOT NULL,
    review_text   TEXT            NULL,
    created_at    DATETIME(6)     NOT NULL,
    updated_at    DATETIME(6)     NOT NULL,
    CONSTRAINT fk_review_recruiter FOREIGN KEY (recruiter_id) REFERENCES user(id) ON DELETE CASCADE,
    CONSTRAINT fk_review_reviewer  FOREIGN KEY (reviewer_id)  REFERENCES user(id) ON DELETE CASCADE,
    CONSTRAINT chk_review_rating CHECK (rating BETWEEN 1 AND 5),
    UNIQUE KEY uniq_recruiter_reviewer (recruiter_id, reviewer_id),
    INDEX idx_review_recruiter (recruiter_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
