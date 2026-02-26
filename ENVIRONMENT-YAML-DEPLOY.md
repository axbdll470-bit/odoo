# رفع المشروع عبر محرر YAML — Environment

## 1. محتوى YAML للصق في المحرر

انسخ **كل** محتوى الملف **deploy-compose.yml** والصقه في تبويب **محرر YAML** (YAML Editor). المتغيرات مضمّنة داخل الـ YAML في قسم `environment` تحت كل خدمة.

---

## 2. مرجع Environment (إن كان المحرر يطلب Environment منفصل)

إذا لوحة الاستضافة تعرض قسم **Environment** منفصل عن الـ YAML، استخدم القيم التالية.

### حاوية قاعدة البيانات (samxodoocu-db / db)

| الاسم (Name)        | القيمة (Value)   |
|---------------------|------------------|
| `POSTGRES_DB`       | `postgres`       |
| `POSTGRES_USER`     | `odoo`           |
| `POSTGRES_PASSWORD` | كلمة سر قوية (اخترها أنت وسجّلها) |

### حاوية Odoo (samxodoocu-odoo / web)

| الاسم (Name) | القيمة (Value) |
|--------------|----------------|
| `HOST`       | `db`           |
| `USER`       | `odoo`         |
| `PASSWORD`   | **نفس** كلمة السر اللي حطيتها في `POSTGRES_PASSWORD` |

---

## 3. إن كان المحرر يدعم متغيرات (مثل ${POSTGRES_PASSWORD})

يمكنك استخدام هذا الـ YAML ووضع **كلمة السر مرة واحدة** في قسم Environment العام:

```yaml
services:
  db:
    image: postgres:16
    container_name: samxodoocu-db
    environment:
      POSTGRES_DB: postgres
      POSTGRES_USER: odoo
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - samxodoocu_postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U odoo -d postgres"]
      interval: 10s
      timeout: 5s
      retries: 5
    restart: always
    networks:
      - odoo_net

  web:
    image: odoo:19
    container_name: samxodoocu-odoo
    depends_on:
      db:
        condition: service_healthy
    ports:
      - "8069:8069"
    environment:
      HOST: db
      USER: odoo
      PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - samxodoocu_odoo_data:/var/lib/odoo
      - ./addons:/mnt/extra-addons
    restart: always
    networks:
      - odoo_net

volumes:
  samxodoocu_postgres_data:
  samxodoocu_odoo_data:

networks:
  odoo_net:
    driver: bridge
```

وفي قسم **Environment** العام في اللوحة أضف سطر واحد:

| الاسم             | القيمة (مثال)     |
|-------------------|--------------------|
| `POSTGRES_PASSWORD` | كلمة سر قوية      |

---

## ملخص سريع

- **كل شيء داخل YAML:** استخدم **deploy-compose.yml** كما هو، وغيّر `odoo_prod_change_me` إلى كلمة سرك في مكانين (تحت `db` وتحت `web` → `PASSWORD`).
- **Environment منفصل:** استخدم الجدولين أعلاه لكل حاوية.
- **Environment عام (متغير واحد):** استخدم الـ YAML مع `${POSTGRES_PASSWORD}` وضَع المتغير في قسم Environment العام.
