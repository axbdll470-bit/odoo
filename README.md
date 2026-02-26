# odoooo

مشروع Odoo 19 مع إضافات مخصصة. جاهز للنشر على VPS عبر Docker (ربط مع GitHub).

## تشغيل محلي

```bash
docker compose -f docker-compose.local.yml up -d
```

ثم افتح: http://localhost:8070

## نشر على السيرفر (من GitHub)

على الـ VPS بعد استنساخ المستودع:

```bash
git clone https://github.com/HuseinGhazala/odoooo.git
cd odoooo
cp .env.example .env && nano .env   # ضع POSTGRES_PASSWORD
docker compose -f docker-compose.prod.yml up -d
```

أو استخدم ملف **deploy-compose.yml** في محرر YAML بلوحة الاستضافة (راجع DEPLOY-VISUAL-EDITOR.md).

## الملفات الرئيسية

| الملف | الاستخدام |
|-------|-----------|
| docker-compose.yml | تشغيل افتراضي |
| docker-compose.local.yml | تشغيل محلي |
| docker-compose.prod.yml | إنتاج (يحتاج .env) |
| deploy-compose.yml | جاهز للصق في لوحة الاستضافة |
| project.yaml | إدارة المشروع بـ YAML |
# odoo
