#!/bin/bash
# Runs once when the Postgres container is first initialized.
# Creates the test database so pytest can connect to it.

set -e

TEST_DB="${TEST_POSTGRES_DB:-ticketdb_test}"

echo "Creating test database: $TEST_DB"
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    SELECT 'CREATE DATABASE "$TEST_DB"'
    WHERE NOT EXISTS (
        SELECT FROM pg_database WHERE datname = '$TEST_DB'
    )\gexec
EOSQL
echo "Test database ready."
