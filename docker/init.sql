-- docker/init.sql
-- Runs automatically when the PostgreSQL container starts for the first time.
-- Grants all privileges on the retail_db to retail_user.

GRANT ALL PRIVILEGES ON DATABASE retail_db TO retail_user;
