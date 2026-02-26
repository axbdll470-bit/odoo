#!/bin/bash
# إنشاء نسخة احتياطية من قاعدة Odoo المحلية بصيغة ZIP جاهزة للرفع في "استعادة قاعدة البيانات"
# الاستخدام: ./backup-for-restore.sh [اسم_القاعدة]
# مثال: ./backup-for-restore.sh live
# الناتج: backup-<اسم_القاعدة>-<تاريخ>.zip — ارفع هذا الملف في "اختيار ملف" ثم Continue

set -e
cd "$(dirname "$0")"

DB_NAME="${1:-live}"
TIMESTAMP=$(date +%Y%m%d-%H%M)
OUTPUT_ZIP="backup-${DB_NAME}-${TIMESTAMP}.zip"
TMP_DIR=$(mktemp -d)
trap "rm -rf $TMP_DIR" EXIT

echo "▶ إنشاء نسخة احتياطية من قاعدة: $DB_NAME"

# 1) dump قاعدة البيانات
echo "  - تصدير SQL..."
docker exec samxodoocu-db-local pg_dump -U odoo -d "$DB_NAME" --no-owner --no-acl -Fp > "$TMP_DIR/dump.sql"

# 2) نسخ الـ filestore من حجم Odoo
echo "  - نسخ filestore..."
mkdir -p "$TMP_DIR/filestore"
docker run --rm \
  -v samxodoocu_odoo_local:/var/lib/odoo:ro \
  -v "$TMP_DIR/filestore:/out" \
  alpine sh -c "cp -a /var/lib/odoo/filestore/$DB_NAME/. /out/ 2>/dev/null || true"

# 3) ضغط بصيغة ZIP (مثل نسخة Odoo)
echo "  - إنشاء ZIP..."
(cd "$TMP_DIR" && zip -rq "$OLDPWD/$OUTPUT_ZIP" dump.sql filestore)

echo ""
echo "✅ تم. الملف الجاهز للرفع: $OUTPUT_ZIP"
echo "   في نافذة «استعادة قاعدة البيانات»: اختيار ملف ← اختر هذا الملف ← Database Name: $DB_NAME (أو أي اسم) ← Continue"
echo ""
