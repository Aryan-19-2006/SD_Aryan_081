-- =============================================================
-- careersync — SQL Schema addendum (MODULE 17: Recruiter Verification)
-- Target: MySQL 8.0+ (InnoDB, utf8mb4)
-- Run after schema_module1.sql
-- =============================================================

-- Module 1's recruiter_profile.verification_status only allowed PENDING/
-- VERIFIED/REJECTED. Module 17 adds SUSPENDED:
ALTER TABLE recruiter_profile
    DROP CHECK chk_rp_status;
ALTER TABLE recruiter_profile
    ADD CONSTRAINT chk_rp_status CHECK (verification_status IN ('PENDING','VERIFIED','REJECTED','SUSPENDED'));

CREATE TABLE IF NOT EXISTS recruiter_verification (
    id             BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    recruiter_id   BIGINT UNSIGNED NOT NULL,
    action         VARCHAR(20)     NOT NULL,
    reviewed_by_id BIGINT UNSIGNED NULL,
    notes          TEXT            NULL,
    created_at     DATETIME(6)     NOT NULL,
    CONSTRAINT fk_verification_recruiter FOREIGN KEY (recruiter_id) REFERENCES user(id) ON DELETE CASCADE,
    CONSTRAINT fk_verification_reviewer FOREIGN KEY (reviewed_by_id) REFERENCES user(id) ON DELETE SET NULL,
    CONSTRAINT chk_verification_action CHECK (action IN ('VERIFIED','REJECTED','SUSPENDED','REINSTATED')),
    INDEX idx_verification_recruiter (recruiter_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
