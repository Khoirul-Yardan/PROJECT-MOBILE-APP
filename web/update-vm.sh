#!/bin/sh
set -eu
cd "$(dirname "$0")"
compose_vm() {
  docker compose -p nawala_yardan -f docker-compose.yml -f docker-compose.vm.yml "$@"
}
compose_vm up -d --build --wait
# Tautan hanya untuk terminal pengelola, jangan ditulis ke log kontainer.
if [ -t 1 ]; then
  compose_vm exec -T admin node lib/login-link.js
else
  echo 'Untuk tautan masuk, jalankan di terminal VM: docker exec ai-hub-admin-yardan node lib/login-link.js'
fi
