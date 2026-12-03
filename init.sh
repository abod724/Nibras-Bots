#!/bin/bash
set -euo pipefail
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" --set=app_password="$GAME_DB_KEY" <<'SQL'
REVOKE CONNECT ON DATABASE marsad FROM PUBLIC;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
CREATE ROLE marsad_api LOGIN PASSWORD :'app_password' NOSUPERUSER NOCREATEDB NOCREATEROLE;
GRANT CONNECT ON DATABASE marsad TO marsad_api;
CREATE SCHEMA game;
GRANT USAGE ON SCHEMA game TO marsad_api;
CREATE TABLE game.records (kind text NOT NULL CHECK (kind IN ('players','rooms')), id uuid NOT NULL, data jsonb NOT NULL CHECK (jsonb_typeof(data)='object'), version bigint NOT NULL DEFAULT 1, updated_at timestamptz NOT NULL DEFAULT now(), PRIMARY KEY(kind,id));
GRANT SELECT, INSERT, UPDATE, DELETE ON game.records TO marsad_api;
SQL
