#!/usr/bin/env bash
set -e

docker compose -f docker-compose.yml pull
docker compose -f docker-compose.yml up -d --force-recreate

