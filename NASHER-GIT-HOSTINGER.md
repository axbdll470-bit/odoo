# نشر المشروع عبر رابط GitHub/GitLab على Hostinger

لوحة Hostinger تسمح بلصق **رابط مستودع Git** (GitHub أو GitLab) وتشغيل التطبيق تلقائياً عبر Docker Compose. اتبع الخطوات التالية.

---

## 1. رفع المشروع إلى GitHub

### إذا لم يكن المشروع على Git بعد

من مجلد المشروع على جهازك:

```bash
cd /Users/husseinghazala/samxodoocu

# تهيئة المستودع
git init

# إضافة الملفات (ملف .env لا يُرفع — موجود في .gitignore)
git add .
git commit -m "إعداد مشروع Odoo للنشر"

# إنشاء مستودع جديد على GitHub من الموقع github.com ثم ربطه
git remote add origin https://github.com/USERNAME/samxodoocu.git
git branch -M main
git push -u origin main
```

غيّر `USERNAME` باسم مستخدمك على GitHub، و`samxodoocu` يمكن تغييره إلى أي اسم مستودع تريده.

### إذا كان المستودع موجوداً بالفعل

```bash
git add .
git commit -m "إضافة docker-compose للنشر التلقائي"
git push
```

---

## 2. الرابط الذي تلصقه في Hostinger

في خانة **"رابط الموقع"** أو **"رابط المستودع"** الصق أحد التاليين:

- **HTTPS (مُوصى به):**  
  `https://github.com/USERNAME/samxodoocu`

- **أو SSH:**  
  `git@github.com:USERNAME/samxodoocu.git`

مثال: إذا كان اسم المستخدم `husseinghazala` واسم المستودع `samxodoocu`:
```text
https://github.com/husseinghazala/samxodoocu
```

---

## 3. اسم المشروع

في خانة **"اسم المشروع"** يمكنك وضع مثلاً: `samxodoocu` أو `odoo`.

---

## 4. متغيرات البيئة (إن وُجدت في لوحة Hostinger)

إذا كانت لوحة النشر تسمح بإضافة **Environment Variables** أو **متغيرات البيئة**، أضف:

| الاسم               | القيمة (مثال)        | الوصف                    |
|---------------------|------------------------|---------------------------|
| `POSTGRES_PASSWORD` | كلمة سر قوية وسرية    | كلمة سر قاعدة PostgreSQL |
| `ODOO_PORT`         | `8069`                 | منفذ Odoo (اختياري)      |

إن لم تضف `POSTGRES_PASSWORD`، المشروع يعمل بكلمة افتراضية داخلية؛ غيّرها لاحقاً من إعدادات الـ VPS أو من ملف `.env` على السيرفر لأمان أفضل.

---

## 5. بعد النشر

- افتح الموقع على: **http://IP_السيرفر:8069** (أو الرابط الذي يعطيك إياه Hostinger).
- أول مرة: أنشئ قاعدة بيانات من واجهة Odoo وثبّت التطبيقات التي تحتاجها.

---

## ملخص

| الخطوة | ما تفعله |
|--------|----------|
| 1 | رفع المشروع إلى GitHub (أو GitLab) كما في القسم 1 |
| 2 | في Hostinger: لصق **رابط المستودع** (مثل `https://github.com/USERNAME/samxodoocu`) |
| 3 | كتابة **اسم المشروع** (مثل `samxodoocu`) |
| 4 | (اختياري) إضافة `POSTGRES_PASSWORD` في متغيرات البيئة |
| 5 | الضغط على **نشر** ثم فتح الموقع على المنفذ 8069 |

المشروع يحتوي على **`docker-compose.yml`** في الجذر، لذلك Hostinger يكتشفه تلقائياً ويشغّل Odoo وقاعدة البيانات دون إعداد إضافي.
