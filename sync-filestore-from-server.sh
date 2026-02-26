#!/bin/bash
# مزامنة الـ filestore من السيرفر إلى البيئة المحلية
# حتى تظهر كل الصور والمرفقات واللوجوهات كما على السيرفر (طباعة الفواتير، أيقونات التطبيقات، إلخ)
#
# الاستخدام:
#   ./sync-filestore-from-server.sh
#   (سيُطلب منك كلمة مرور السيرفر مرة واحدة. إذا كان الـ filestore داخل Docker على السيرفر، السكربت يجربه تلقائياً.)
#
# اختياري: DB_NAME=live SERVER_ODOO_CONTAINER=اسم_حاوية_odoo ./sync-filestore-from-server.sh

set -e
cd "$(dirname "$0")"

SERVER_USER="${SERVER_USER:-root}"
SERVER_HOST="${SERVER_HOST:-199.247.4.221}"
DB_NAME="${DB_NAME:-live}"
BACKUP_DIR="./backups/filestore"
LOCAL_FILESTORE="${BACKUP_DIR}/${DB_NAME}"
TAR_FILE="${BACKUP_DIR}/filestore_${DB_NAME}.tar"
VOLUME_NAME="samxodoocu_odoo_local"

echo "▶ مزامنة filestore من السيرفر إلى المحلي..."
echo "   السيرفر: ${SERVER_USER}@${SERVER_HOST}"
echo "   قاعدة البيانات: ${DB_NAME}"
echo ""

mkdir -p "$BACKUP_DIR"

# ——— الطريقة 1: rsync إذا كان المسار على المضيف (bind mount) ———
SERVER_FILESTORE="${SERVER_FILESTORE:-}"
if [[ -n "$SERVER_FILESTORE" ]]; then
  echo "▶ جاري التجربة عبر rsync: ${SERVER_FILESTORE}"
  if rsync -avz --progress -e "ssh -o StrictHostKeyChecking=no" \
      "${SERVER_USER}@${SERVER_HOST}:${SERVER_FILESTORE}/" \
      "${LOCAL_FILESTORE}/" 2>/dev/null; then
    echo "✅ تم التنزيل عبر rsync."
    GOT_FILESTORE=1
  else
    GOT_FILESTORE=
  fi
else
  GOT_FILESTORE=
fi

# ——— الطريقة 2: إذا لم نحصل على الملفات، نجرب من داخل حاوية Docker على السيرفر ———
if [[ -z "$GOT_FILESTORE" ]]; then
  CONTAINER="${SERVER_ODOO_CONTAINER:-}"
  if [[ -n "$CONTAINER" ]]; then
    echo "▶ استخدام الحاوية: ${CONTAINER}"
  else
    echo "▶ جلب الـ filestore من السيرفر (كلمة المرور تُطلب مرة واحدة فقط)..."
  fi
  echo "   قد يستغرق دقائق حسب حجم الملفات..."
  # اتصال SSH واحد: اكتشاف الحاوية ثم تشغيل tar — كلمة المرور مرة واحدة فقط
  if [[ -n "$CONTAINER" ]]; then
    REMOTE_CMD="docker exec ${CONTAINER} tar cf - -C /var/lib/odoo filestore/${DB_NAME}"
  else
    REMOTE_CMD="C=\$(docker ps --format '{{.Names}}' | grep -iE 'odoo|web' | head -1); [ -z \"\$C\" ] && C=\$(docker ps --format '{{.Names}}' | head -1); docker exec \"\$C\" tar cf - -C /var/lib/odoo filestore/${DB_NAME}"
  fi
  if ssh -o StrictHostKeyChecking=no "${SERVER_USER}@${SERVER_HOST}" "$REMOTE_CMD" > "${TAR_FILE}" 2>/tmp/sync_filestore_err.$$; then
    :
  fi
  ERR=$(cat /tmp/sync_filestore_err.$$ 2>/dev/null)
  rm -f /tmp/sync_filestore_err.$$
  if [[ -s "${TAR_FILE}" ]]; then
    echo "✅ تم تنزيل أرشيف الـ filestore."
    echo "   جاري فك الضغط..."
    rm -rf "${LOCAL_FILESTORE}"
    mkdir -p "$(dirname "$LOCAL_FILESTORE")"
    tar xf "${TAR_FILE}" -C "${BACKUP_DIR}"
    rm -f "${TAR_FILE}"
    GOT_FILESTORE=1
  else
    [[ -n "$ERR" ]] && echo "   خطأ من السيرفر: $ERR"
    echo ""
    echo "⚠️ فشل جلب الـ filestore. جرّب:"
    echo "   1. كلمة المرور صحيحة (تُطلب مرة واحدة فقط)."
    echo "   2. اسم الحاوية معروف؟ شغّل: SERVER_ODOO_CONTAINER=odoo-web-1 ./sync-filestore-from-server.sh"
    echo "   3. قاعدة البيانات باسم آخر؟ شغّل: DB_NAME=الاسم ./sync-filestore-from-server.sh"
    echo "   4. للتأكد من المجلد على السيرفر: ssh root@${SERVER_HOST} 'docker exec odoo-web-1 ls /var/lib/odoo/filestore/'"
    exit 1
  fi
fi

# ——— نسخ إلى volume المحلي ———
echo ""
echo "▶ إيقاف Odoo المحلي مؤقتاً..."
if command -v docker compose &>/dev/null; then
  docker compose -f docker-compose.local.yml stop web || true
else
  docker-compose -f docker-compose.local.yml stop web || true
fi

echo "▶ نسخ الـ filestore إلى volume المحلي..."
docker run --rm \
  -v "${VOLUME_NAME}:/var/lib/odoo" \
  -v "$(pwd)/${LOCAL_FILESTORE}:/source:ro" \
  alpine sh -c "mkdir -p /var/lib/odoo/filestore && cp -a /source/. /var/lib/odoo/filestore/${DB_NAME}/"
echo "✅ تم نسخ الملفات."

echo ""
echo "▶ تشغيل Odoo المحلي مرة أخرى..."
if command -v docker compose &>/dev/null; then
  docker compose -f docker-compose.local.yml start web
else
  docker-compose -f docker-compose.local.yml start web
fi

echo ""
echo "✅ انتهى. افتح http://localhost:8070 وحدّث الصفحة (أو أعد تسجيل الدخول)."
echo "   يفترض أن تظهر اللوجوهات وطباعة الفواتير والصور كما على السيرفر."
