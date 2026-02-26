#!/bin/bash
# تشغيل Odoo على السيرفر (إنتاج) — نفّذ على الـ VPS بعد رفع المشروع
# استخدم: ./start-prod.sh

set -e
cd "$(dirname "$0")"

if [ ! -f .env ]; then
  echo "❌ ملف .env غير موجود."
  echo "   انسخ .env.example إلى .env وعدّل POSTGRES_PASSWORD:"
  echo "   cp .env.example .env && nano .env"
  exit 1
fi

echo "▶ تشغيل Odoo وقاعدة البيانات..."
docker compose -f docker-compose.prod.yml up -d

echo ""
echo "✅ تم. انتظر نحو 30 ثانية ثم افتح المتصفح على:"
echo "   http://$(hostname -I | awk '{print $1}'):8069"
echo "   أو http://IP_السيرفر:8069"
echo ""
echo "إيقاف: docker compose -f docker-compose.prod.yml down"
echo "سجلات: docker compose -f docker-compose.prod.yml logs -f web"
echo ""
