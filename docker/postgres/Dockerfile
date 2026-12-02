# Postgres image for Nowing: pgvector + PostGIS.
#
# pgvector/pgvector:pg17 ships the vector extension only. spatial_planning_zones
# (Geometry/MULTIPOLYGON) needs postgis binaries, and the fresh-DB bootstrap
# (alembic env.py _fast_forward_fresh_db) runs CREATE EXTENSION postgis before
# create_all — on the stock pgvector image that fails with "control file
# missing" and a fresh deploy never boots.
#
# Build once per release:  docker build -t nowing-postgres:pg17-vector-postgis .
# (staging epsilon already runs this recipe; see
# nowing_backend/docs/ops/FORENSICS-2026-12-02-staging-fresh-db-bootstrap-drift.md)

FROM pgvector/pgvector:pg17

RUN apt-get update \
    && apt-get install -y --no-install-recommends postgresql-17-postgis-3 \
    && rm -rf /var/lib/apt/lists/*
