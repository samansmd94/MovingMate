#!/bin/sh
(
  set -eu

  : "${POSTGRES_USER:?Set POSTGRES_USER to the bootstrap administrator}"
  : "${APP_DB_NAME:?Set APP_DB_NAME to the application database name}"
  : "${APP_DB_USER:?Set APP_DB_USER to the application role}"
  : "${APP_DB_PASSWORD:?Set APP_DB_PASSWORD to the application role password}"
  : "${TEST_DB_PASSWORD:?Set TEST_DB_PASSWORD to the test role password}"

  case "$APP_DB_USER" in
    "$POSTGRES_USER"|postgres|movemate_test)
      printf '%s\n' 'APP_DB_USER must be distinct from the bootstrap and test roles.' >&2
      exit 1
      ;;
  esac
  case "$APP_DB_NAME" in
    postgres|template0|template1)
      printf '%s\n' 'APP_DB_NAME must be a dedicated application database.' >&2
      exit 1
      ;;
  esac

  psql --no-psqlrc --quiet --set=ON_ERROR_STOP=1 --set=VERBOSITY=terse \
    --username "$POSTGRES_USER" --dbname postgres <<'SQL'
SET log_min_error_statement = 'panic';
\getenv app_db APP_DB_NAME
\getenv app_user APP_DB_USER
\getenv app_password APP_DB_PASSWORD
\getenv test_password TEST_DB_PASSWORD
CREATE ROLE :"app_user" LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD :'app_password';
CREATE DATABASE :"app_db" OWNER :"app_user";
REVOKE ALL ON DATABASE :"app_db" FROM PUBLIC;
CREATE ROLE movemate_test LOGIN NOSUPERUSER CREATEDB NOCREATEROLE PASSWORD :'test_password';
SQL
)
