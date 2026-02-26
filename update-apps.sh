#!/bin/bash
# تحديث (ترقية) كل التطبيقات المثبتة في قاعدة البيانات المحلية
# الاستخدام: ./update-apps.sh   أو   DB_NAME=live ./update-apps.sh

set -e
cd "$(dirname "$0")"

DB_NAME="${DB_NAME:-live}"

echo "▶ إيقاف Odoo المحلي مؤقتاً..."
docker compose -f docker-compose.local.yml stop web 2>/dev/null || docker-compose -f docker-compose.local.yml stop web 2>/dev/null || true

echo "▶ إصلاح صلاحيات مجلد filestore..."
docker run --rm \
  -v samxodoocu_odoo_local:/var/lib/odoo \
  alpine sh -c "chown -R 100:101 /var/lib/odoo/filestore 2>/dev/null || true"

echo "▶ ترقية كل التطبيقات في قاعدة: ${DB_NAME}..."
docker run --rm \
  --user 100:101 \
  --network container:samxodoocu-db-local \
  -e HOST=db \
  -e USER=odoo \
  -e PASSWORD=odoo_local_dev \
  -v samxodoocu_odoo_local:/var/lib/odoo \
  -v "$(pwd)/addons:/mnt/extra-addons" \
  odoo:19 \
  odoo -d "${DB_NAME}" -u all --stop-after-init --db_host=127.0.0.1

echo ""
echo "▶ تشغيل Odoo المحلي مرة أخرى..."
docker compose -f docker-compose.local.yml start web 2>/dev/null || docker-compose -f docker-compose.local.yml start web

echo ""
echo "✅ تم. حدّث الصفحة على http://localhost:8070"
