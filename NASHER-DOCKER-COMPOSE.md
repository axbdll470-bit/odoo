# نشر الموقع بـ Docker Compose

خطوات نشر مشروع Odoo على السيرفر باستخدام **Docker Compose** فقط.

---

## الطريقة 1: نشر يدوي على VPS (SSH + Docker Compose)

### الخطوة 1 — الدخول للسيرفر وتثبيت Docker

```bash
ssh root@IP_السيرفر
```

ثم على السيرفر (Ubuntu/Debian):

```bash
apt update && apt install -y ca-certificates curl gnupg
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg
chmod a+r /etc/apt/keyrings/docker.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | tee /etc/apt/sources.list.d/docker.list > /dev/null
apt update
apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
docker --version && docker compose version
```

### الخطوة 2 — نقل المشروع إلى السيرفر

**من جهازك** (غيّر `IP_السيرفر`):

```bash
cd /Users/husseinghazala/samxodoocu
rsync -avz -e "ssh -o StrictHostKeyChecking=no" \
  --exclude backups --exclude .git --exclude __pycache__ \
  ./ root@IP_السيرفر:/opt/samxodoocu/
```

أو إذا المشروع على GitHub، **على السيرفر**:

```bash
mkdir -p /opt/samxodoocu && cd /opt/samxodoocu
git clone https://github.com/USERNAME/samxodoocu.git .
```

### الخطوة 3 — إعداد كلمة السر (اختياري لكن موصى به)

على السيرفر:

```bash
cd /opt/samxodoocu
cp .env.example .env
nano .env
```

ضع سطراً مثل (واستبدل بكلمة سر قوية):

```
POSTGRES_PASSWORD=كلمة_سر_قوية
```

احفظ واخرج من nano (`Ctrl+O` ثم Enter ثم `Ctrl+X`). إن لم تنشئ `.env`، المشروع يعمل بالكلمة الافتراضية في `docker-compose.yml`.

### الخطوة 4 — تشغيل الموقع بـ Docker Compose

على السيرفر:

```bash
cd /opt/samxodoocu
docker compose up -d
```

انتظر نحو 30 ثانية ثم افتح في المتصفح:

**http://IP_السيرفر:8069**

### الخطوة 5 — فتح المنفذ في الجدار الناري (إن وُجد)

```bash
ufw allow 22/tcp
ufw allow 8069/tcp
ufw enable
ufw status
```

---

## الطريقة 2: نشر تلقائي من GitHub (لوحة Hostinger)

1. ارفع المشروع إلى GitHub (المجلد فيه `docker-compose.yml`).
2. من لوحة Hostinger: **نشر التطبيق** → الصق رابط المستودع، مثلاً:
   ```
   https://github.com/USERNAME/samxodoocu
   ```
3. اسم المشروع: مثلاً `samxodoocu`.
4. (إن وُجدت) أضف متغير البيئة: `POSTGRES_PASSWORD` = كلمة سر قوية.
5. اضغط **نشر**. Hostinger يشغّل `docker compose up` تلقائياً.

بعد النشر افتح: **http://IP_السيرفر:8069**.

---

## أوامر مفيدة بعد النشر

| المهمة | الأمر |
|--------|--------|
| إيقاف الموقع | `cd /opt/samxodoocu && docker compose down` |
| تشغيله مرة أخرى | `docker compose up -d` |
| عرض السجلات | `docker compose logs -f web` |
| إعادة تشغيل Odoo فقط | `docker restart samxodoocu-odoo` |

الملف المستخدم هو **`docker-compose.yml`** في جذر المشروع — لا تحتاج تحديد ملف آخر.
