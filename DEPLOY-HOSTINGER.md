# رفع مشروع Odoo (samxodoocu) على VPS هوستنجر

دليل خطوة بخطوة لنشر المشروع على VPS جديد من Hostinger.

---

## 1. ما تحتاجه

- **VPS من Hostinger** مفعّل وله عنوان IP عام.
- **بيانات الدخول:** من لوحة Hostinger (hPanel) → VPS → SSH Access: عنوان IP، اسم المستخدم (غالباً `root`)، وكلمة السر أو مفتاح SSH.
- **المشروع** على جهازك في مجلد `samxodoocu`.

### استخدام مفتاح SSH (اختياري — موصى به)

لديك مفتاح SSH عام محفوظ في المشروع في الملف **`hostinger-ssh-key.pub`**. لإضافة المفتاح على هوستنجر والاتصال بدون كلمة سر:

1. افتح **لوحة Hostinger (hPanel)** → **VPS** → **SSH Access** (أو **SSH Keys**).
2. اختر **Add SSH Key** أو **إضافة مفتاح SSH**.
3. انسخ محتوى الملف `hostinger-ssh-key.pub` بالكامل (سطر واحد يبدأ بـ `ssh-rsa`) والصقه في الحقل.
4. احفظ المفتاح وربطه بحساب الـ VPS إذا طُلِب منك ذلك.

بعدها يمكنك الدخول من جهازك بأمر `ssh root@IP_السيرفر` دون إدخال كلمة السر، بشرط أن يكون المفتاح **الخاص** المقابل لهذا المفتاح العام موجوداً على جهازك (عادةً في `~/.ssh/id_rsa` أو الملف الذي أنشأت به المفتاح). إذا كان المفتاح الخاص في مسار آخر استخدم:

```bash
ssh -i مسار_المفتاح_الخاص root@IP_السيرفر
```

---

## 2. الدخول إلى السيرفر عبر SSH

من جهازك (Terminal أو PowerShell):

```bash
ssh root@IP_السيرفر
```

مثال إذا كان IP هو `123.45.67.89`:

```bash
ssh root@123.45.67.89
```

أدخل كلمة السر عندما يُطلب منك. أول دخول قد يطلب منك تأكيد بصمة السيرفر — اكتب `yes`.

---

## 3. تثبيت Docker و Docker Compose على الـ VPS

بعد الدخول إلى السيرفر نفّذ الأوامر التالية (نظام Ubuntu/Debian):

```bash
# تحديث الحزم
apt update && apt upgrade -y

# تثبيت Docker
apt install -y ca-certificates curl gnupg
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg
chmod a+r /etc/apt/keyrings/docker.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | tee /etc/apt/sources.list.d/docker.list > /dev/null
apt update
apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# التحقق
docker --version
docker compose version
```

إذا كان السيرفر على **CentOS/AlmaLinux** استخدم أوامر التثبيت الخاصة به من [وثائق Docker](https://docs.docker.com/engine/install/).

---

## 4. إنشاء مجلد المشروع على السيرفر

على السيرفر (داخل SSH):

```bash
mkdir -p /opt/samxodoocu
cd /opt/samxodoocu
```

المسار `/opt/samxodoocu` يمكن تغييره إلى أي مسار تفضله (مثل `/var/www/samxodoocu`).

---

## 5. رفع ملفات المشروع من جهازك إلى الـ VPS

من **جهازك** (ليس من داخل SSH)، من مجلد المشروع:

```bash
cd /Users/husseinghazala/samxodoocu

# رفع الملفات (غيّر IP_السيرفر بالـ IP الحقيقي)
rsync -avz --progress \
  -e "ssh -o StrictHostKeyChecking=no" \
  --exclude 'backups' \
  --exclude '.git' \
  --exclude '__pycache__' \
  ./ root@IP_السيرفر:/opt/samxodoocu/
```

مثال:

```bash
rsync -avz --progress -e "ssh -o StrictHostKeyChecking=no" \
  --exclude 'backups' --exclude '.git' --exclude '__pycache__' \
  ./ root@123.45.67.89:/opt/samxodoocu/
```

- إذا لم يكن `rsync` مثبتاً على جهازك (Mac عادةً موجود)، يمكن استخدام **SCP**:

```bash
scp -r addons docker-compose.prod.yml .env.example start-prod.sh root@IP_السيرفر:/opt/samxodoocu/
```

ثم إنشاء ملف `.env` على السيرفر (انظر الخطوة التالية).

---

## 6. إعداد ملف البيئة (.env) على السيرفر

على السيرفر (SSH):

```bash
cd /opt/samxodoocu
cp .env.example .env
nano .env
```

عدّل السطر التالي وضع كلمة سر قوية لقاعدة البيانات:

```
POSTGRES_PASSWORD=كلمة_سر_قوية_وفريدة
ODOO_PORT=8069
```

احفظ الملف (في nano: `Ctrl+O` ثم Enter ثم `Ctrl+X`).

**مهم:** لا تشارك ملف `.env` ولا ترفعه إلى أي مكان عام.

---

## 7. تشغيل Odoo وقاعدة البيانات

على السيرفر:

```bash
cd /opt/samxodoocu
chmod +x start-prod.sh   # مرة واحدة فقط
./start-prod.sh
```

أو بدون السكربت:

```bash
docker compose -f docker-compose.prod.yml up -d
```

انتظر حتى تصبح الحاويات جاهزة (حوالي 30 ثانية)، ثم تحقق:

```bash
docker compose -f docker-compose.prod.yml ps
```

يجب أن ترى حاويتين: `samxodoocu-db` و `samxodoocu-odoo` بحالة `Up`.

---

## 8. فتح Odoo من المتصفح

افتح في المتصفح:

```
http://IP_السيرفر:8069
```

مثال: `http://123.45.67.89:8069`

- **أول مرة:** ستظهر صفحة إنشاء قاعدة بيانات. اختر اسم قاعدة (مثل `live` أو `production`) وكلمة سر للمستخدم المسؤول في Odoo، ثم أكمل الإعداد.
- إذا كان عندك **نسخة احتياطية (dump)** من السيرفر القديم، يمكن استعادتها على هذا الـ VPS (انظر قسم النسخ الاحتياطية والاستعادة أدناه).

---

## 9. الجدار الناري (Firewall) — فتح المنفذ 8069

حتى يصل المستخدمون إلى Odoo، يجب السماح للمنفذ 8069:

**إذا كان السيرفر يستخدم `ufw`:**

```bash
ufw allow 22/tcp
ufw allow 8069/tcp
ufw enable
ufw status
```

**في لوحة Hostinger (hPanel):**  
إذا كان هناك جدار ناري أو أمان للـ VPS، أضف قاعدة تسمح بـ **TCP منفذ 8069** للـ IP العام للسيرفر أو للجميع حسب حاجتك.

---

## 10. (اختياري) ربط دومين بدلاً من الـ IP

- في لوحة الدومين (عند هوستنجر أو المسجّل) اضبط **A Record** يشير إلى `IP_السيرفر`.
- بعد انتشار الـ DNS يمكن الدخول عبر: `http://yourdomain.com:8069`.

إذا أردت تشغيل Odoo على المنفذ 80 بدون كتابة `:8069`، تحتاج **Nginx** كـ reverse proxy (يمكن إضافته لاحقاً).

---

## 11. أوامر مفيدة على السيرفر

| المهمة | الأمر |
|--------|--------|
| إيقاف Odoo وقاعدة البيانات | `cd /opt/samxodoocu && docker compose -f docker-compose.prod.yml down` |
| تشغيلهما مرة أخرى | `docker compose -f docker-compose.prod.yml up -d` |
| عرض السجلات | `docker compose -f docker-compose.prod.yml logs -f web` |
| دخول shell داخل حاوية Odoo | `docker exec -it samxodoocu-odoo bash` |

---

## 12. النسخ الاحتياطي والاستعادة

### أخذ نسخة احتياطية من قاعدة البيانات

على السيرفر:

```bash
docker exec samxodoocu-db pg_dump -U odoo -Fc اسم_قاعدة_البيانات > /opt/samxodoocu/backup_$(date +%Y%m%d).dump
```

مثال لاسم قاعدة `live`:

```bash
mkdir -p /opt/samxodoocu/backups
docker exec samxodoocu-db pg_dump -U odoo -Fc live > /opt/samxodoocu/backups/live_$(date +%Y%m%d).dump
```

### استعادة dump على الـ VPS الجديد

إذا نقلت ملف الـ dump إلى السيرفر (مثلاً في `/opt/samxodoocu/backups/live.dump`):

```bash
# إنشاء قاعدة البيانات إن لم تكن موجودة
docker exec -i samxodoocu-db psql -U odoo -d postgres -c "CREATE DATABASE live;"

# استعادة الـ dump (غيّر اسم الملف واسم القاعدة حسب وضعك)
docker exec -i samxodoocu-db pg_restore -U odoo -d live -Fc --no-owner --no-acl < /opt/samxodoocu/backups/live.dump
```

لا تنسَ نسخ مجلد **filestore** الخاص بنفس قاعدة البيانات من السيرفر القديم إن وُجد، ووضعه في volume أو مسار Odoo على السيرفر الجديد حتى تظهر المرفقات والصور بشكل صحيح.

---

## 13. رفع تحديثات الإضافات لاحقاً

بعد تعديل الإضافات على جهازك، ارفع مجلد الإضافات فقط:

```bash
rsync -avz -e "ssh -o StrictHostKeyChecking=no" \
  addons/ root@IP_السيرفر:/opt/samxodoocu/addons/
```

ثم على السيرفر أعد تشغيل حاوية Odoo:

```bash
docker restart samxodoocu-odoo
```

وحدّث قائمة التطبيقات من داخل Odoo (تحديث قائمة التطبيقات ثم ترقية الإضافات إن لزم).

---

## ملخص سريع

1. الدخول SSH: `ssh root@IP_السيرفر`
2. تثبيت Docker و Docker Compose.
3. إنشاء `/opt/samxodoocu` ورفع المشروع (rsync أو scp).
4. نسخ `.env.example` إلى `.env` وتعديل `POSTGRES_PASSWORD`.
5. تشغيل: `docker compose -f docker-compose.prod.yml up -d`
6. فتح المتصفح: `http://IP_السيرفر:8069`
7. فتح المنفذ 8069 في الجدار الناري و(اختياري) ربط الدومين.

إذا واجهت رسالة خطأ معينة، انسخها واذكر في أي خطوة ظهرت وسنضيف لها حلاً في هذا الدليل.
