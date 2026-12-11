-- FILE: infra/postgres/init.sql
-- DOES: Creates one Postgres database per data-owning service on first start.
-- HOLDS: CREATE DATABASE lead; (add more as services gain tables).
CREATE DATABASE lead;
