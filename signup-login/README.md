# پروژهٔ ثبت‌نام و ورود

این پروژه یک API برای ثبت حساب، ورود، دریافت اطلاعات کاربر و خروج است. از SQLite برای ذخیرهٔ حساب‌ها و از توکن تصادفی برای نگهداری نشست ورود استفاده می‌کند.

```text
signup-login/
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   └── users.db
├── frontend/
│   └── index.html
└── README.md
```

## ۱. اجرای بک‌اند

این پروژه باید روی پورت 8001 اجرا شود تا هم‌زمان با پروژهٔ CRUD روی پورت 8000 کار کند:

### ساخت و فعال‌کردن محیط مجازی

اگر برای این مخزن قبلاً محیط `.venv` ساخته‌اید، نیازی به ساخت مجدد نیست. هر ترمینال جدیدی را از پوشهٔ اصلی مخزن فعال کنید:

```powershell
.\.venv\Scripts\Activate.ps1
```

ابتدای خط ترمینال باید `(.venv)` را نشان دهد.

اگر هنوز `.venv` ندارید، ابتدا آن را بسازید:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

اگر PowerShell فایل فعال‌سازی را مسدود کرد، فقط برای همین ترمینال این کار را انجام دهید:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### ورود به پوشهٔ پروژه و نصب بسته‌ها

```powershell
Set-Location .\signup-login\backend
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8001
```

آدرس‌های پروژه:

- http://127.0.0.1:8001
- مستندات Swagger: http://127.0.0.1:8001/docs
- پایگاه‌داده: `backend/users.db`

## ۲. اجرای فرانت‌اند

فایل `frontend/index.html` را مستقیماً در مرورگر باز کنید.

یا سرور محلی را اجرا کنید:

```powershell
Set-Location .\signup-login\frontend
python -m http.server 5501
```

سپس http://127.0.0.1:5501 را باز کنید.

> مقدار `API` در ابتدای اسکریپت `index.html` باید با پورت 8001 هماهنگ باشد.

## ۳. مسیرهای API

| عملیات | روش HTTP | آدرس | توضیح |
|---|---|---|---|
| ثبت‌نام | POST | `/register` | ایجاد حساب |
| ورود | POST | `/login` | دریافت توکن |
| اطلاعات من | GET | `/me` | نیازمند توکن معتبر |
| خروج | POST | `/logout` | لغو توکن |

نمونهٔ بدنهٔ درخواست ثبت‌نام یا ورود:

```json
{
  "username": "sara",
  "password": "secret1"
}
```

## ۴. روش کار ورود

1. رمز عبور با PBKDF2 و یک نمک تصادفی هش می‌شود.
2. فقط هش رمز و نمک در پایگاه‌داده ذخیره می‌شوند؛ رمز اصلی ذخیره نمی‌شود.
3. ورود موفق یک توکن تصادفی ایجاد می‌کند.
4. فرانت‌اند توکن را در `localStorage` نگه می‌دارد.
5. درخواست‌های محافظت‌شده توکن را در هدر `Authorization: Bearer <token>` ارسال می‌کنند.

توکن‌ها صرفاً در حافظهٔ بک‌اند نگهداری می‌شوند؛ راه‌اندازی مجدد سرور باعث خروج همهٔ کاربران می‌شود.
