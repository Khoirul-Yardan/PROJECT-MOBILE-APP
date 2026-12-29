#!/bin/sh
set -eu
cd "$(dirname "$0")"
compose_vm() {
  docker compose -p nawala_yardan -f docker-compose.yml -f docker-compose.vm.yml "$@"
}
compose_vm up -d --build --wait
echo 'Panel admin siap di https://nawala.hcm-lab.id/admin/'
