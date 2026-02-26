#!/bin/bash
# تشغيل Odoo محلياً — نفّذ هذا الملف بعد ما Docker يكون شغّال

set -e
cd "$(dirname "$0")"

if ! docker info >/dev/null 2>&1; then
  echo "❌ Docker غير شغّال."
  echo "   افتح تطبيق Docker Desktop وانتظر حتى يصبح جاهزاً (أيقونة الحوت في الشريط)، ثم نفّذ:"
  echo "   ./start-local.sh"
  exit 1
fi

echo "▶ تشغيل قاعدة البيانات و Odoo..."
if command -v docker compose &>/dev/null; then
  docker compose -f docker-compose.local.yml up -d
else
  docker-compose -f docker-compose.local.yml up -d
fi

echo ""
echo "✅ تم. انتظر 20–30 ثانية ثم افتح المتصفح على:"
echo "   http://localhost:8070"
echo ""
echo "أول مرة: أنشئ قاعدة بيانات جديدة (مثلاً: odoo_dev) من الصفحة اللي تظهر."
echo "إيقاف: docker compose -f docker-compose.local.yml down"
echo ""
