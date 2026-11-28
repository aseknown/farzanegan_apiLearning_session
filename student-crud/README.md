# پروژهٔ مدیریت دانش‌آموزان

این پروژه یک بک‌اند FastAPI و یک فرانت‌اند سادهٔ HTML/JavaScript است. عملیات CRUD را از طریق HTTP آموزش می‌دهد:

- CREATE: افزودن
- READ: خواندن
- UPDATE: ویرایش
- DELETE: حذف

```text
student-crud/
├── backend/
│   ├── main.py
│   └── requirements.txt
├── frontend/
│   └── index.html
└── README.md
```

## ۱. اجرای بک‌اند

ابتدا پوشهٔ اصلی `farzanegan_apiLearning_session` را در VS Code باز کنید و ترمینال جدیدی بسازید.

### ساخت و فعال‌کردن محیط مجازی

این پروژه فقط یک بار نیاز به ساخت محیط مجازی دارد. از پوشهٔ اصلی مخزن اجرا کنید:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

نام `(.venv)` باید ابتدای خط ترمینال دیده شود. هر ترمینال جدیدی باید دوباره فعال شود:

```powershell
.\.venv\Scripts\Activate.ps1
```

اگر خطای `running scripts is disabled on this system` دریافت کردید:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### ورود به پوشه و نصب وابستگی‌ها

اکنون به پوشهٔ بک‌اند بروید و بسته‌ها را نصب کنید:

```powershell
Set-Location .\student-crud\backend
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```

پس از اجرا، آدرس‌ها:

- http://127.0.0.1:8000
- مستندات Swagger: http://127.0.0.1:8000/docs
- مستندات ReDoc: http://127.0.0.1:8000/redoc

برای توقف سرور از `Ctrl+C` استفاده کنید.

## ۲. اجرای فرانت‌اند

فایل `frontend/index.html` را مستقیماً در مرورگر باز کنید.

یا یک سرور محلی اجرا کنید:

```powershell
Set-Location .\student-crud\frontend
python -m http.server 5500
```

سپس http://127.0.0.1:5500 را باز کنید.

> صفحهٔ فرانت‌اند با بک‌اند روی پورت 8000 ارتباط دارد. در صورت تغییر پورت، مقدار `API` در ابتدای اسکریپت `index.html` را تغییر دهید.

## ۳. آدرس‌ها و داده‌ها

| عملیات | روش HTTP | آدرس |
|---|---|---|
| افزودن | POST | `/students` |
| خواندن همه | GET | `/students` |
| ویرایش | PUT | `/students/{id}` |
| حذف | DELETE | `/students/{id}` |

نمونهٔ بدنهٔ JSON برای افزودن یا ویرایش:

```json
{
  "name": "Sara",
  "age": 20,
  "email": "sara@example.com"
}
```

داده‌ها در یک لیست Python هستند. توقف یا راه‌اندازی مجدد بک‌اند باعث پاک شدن اطلاعات می‌شود.

## ۴. اتصال فرانت‌اند و بک‌اند

- `fetch()` درخواست HTTP را از JavaScript می‌فرستد.
- FastAPI درخواست را پردازش می‌کند.
- کلاس `Student` با Pydantic نوع و وجود فیلدها را بررسی می‌کند.
- پاسخ JSON در مرورگر دریافت و روی صفحه نمایش داده می‌شود.
