-- =========================================================
-- Secure AI KYC Platform - Database Schema
-- =========================================================

-- Enable UUID support
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- =========================================================
-- USER & AUTH TABLES
-- =========================================================

CREATE TABLE app_user (
    user_id            UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username           VARCHAR(100) UNIQUE NOT NULL,
    password_hash      VARCHAR(255) NOT NULL,
    role               VARCHAR(30) NOT NULL CHECK (role IN ('CUSTOMER','COMPLIANCE','ADMIN')),
    is_active           BOOLEAN NOT NULL DEFAULT TRUE,
    created_at         TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_user_role ON app_user(role);

-- =========================================================
-- KYC CASE
-- =========================================================

CREATE TABLE kyc_case (
    kyc_id             UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id            UUID NOT NULL,
    status             VARCHAR(30) NOT NULL CHECK (
        status IN (
            'DRAFT',
            'IN_VERIFICATION',
            'REUPLOAD_REQUIRED',
            'MANUAL_REVIEW',
            'VERIFIED',
            'REJECTED'
        )
    ),
    risk_score         DECIMAL_
