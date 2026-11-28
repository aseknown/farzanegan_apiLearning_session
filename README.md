# آموزش اجرای پروژه‌های FastAPI و JavaScript

این مخزن برای یادگیری پایه‌های برنامه‌نویسی API و اتصال فرانت‌اند به بک‌اند است. هر پروژه شامل یک بک‌اند FastAPI و یک صفحهٔ HTML ساده است و نیازی به فریم‌ورک فرانت‌اند ندارد.

## پیش‌نیازها

- نصب Python نسخهٔ 3.10 یا جدیدتر
- نصب مرورگر Chrome یا هر مرورگر دیگر
- توصیه‌شده: VS Code
- دسترسی به ترمینال PowerShell یا Terminal

برای بررسی نسخهٔ Python در ویندوز:

```powershell
python --version
```

اگر دستور بالا را شناخت نبود، یکی از دستورات زیر را امتحان کنید:

```powershell
py --version
```

> تمام دستورات زیر را در پوشهٔ اصلی پروژه اجرا کنید.

## راه‌اندازی ریشهٔ پروژه

برای جدا کردن بسته‌های نصب‌شده از پروژه‌های دیگر، ابتدا محیط مجازی بسازید:

```powershell
cd C:\Users\samadi\Downloads\farzanegan_apiLearning_session
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

اگر PowerShell اجرای اسکریپت را نپذیرفت، فقط یک بار PowerShell را با این دستور تنظیم کنید:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

هر ترمینال جدیدی که باز می‌کنید باید محیط مجازی را دوباره فعال کند.

---

## پروژهٔ یک: مدیریت دانش‌آموزان (CRUD)

پروژهٔ `student-crud` عملیات ایجاد، خواندن، ویرایش و حذف را آموزش می‌دهد.

### اجرای بک‌اند

ترمینال اول را باز کنید:

```powershell
cd C:\Users\samadi\Downloads\farzanegan_apiLearning_session\student-crud\backend
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```

پس از اجرای موفق، این آدرس‌ها در دسترس هستند:

- صفحهٔ اصلی API: http://127.0.0.1:8000
- مستندات تعاملی Swagger: http://127.0.0.1:8000/docs
- مستندات ReDoc: http://127.0.0.1:8000/redoc

### اجرای فرانت‌اند

ترمینال اول را باز گذاشته و روش موردنظر را انتخاب کنید.

#### روش اول: باز کردن مستقیم فایل

فایل زیر را مستقیماً در مرورگر باز کنید:

```text
student-crud\frontend\index.html
```

یا در VS Code روی فایل راست‌کلیک کنید و گزینهٔ «Reveal in File Explorer» را انتخاب کنید.

#### روش دوم: اجرای سرور فایل‌ها

ترمینال دوم را باز کنید:

```powershell
cd C:\Users\samadi\Downloads\farzanegan_apiLearning_session\student-crud\frontend
python -m http.server 5500
```

سپس این آدرس را در مرورگر باز کنید:

```text
http://127.0.0.1:5500
```

### نمونهٔ آدرس‌های API

| عملیات | HTTP | آدرس |
|---|---|---|
| افزودن دانش‌آموز | POST | http://127.0.0.1:8000/students |
| دریافت همهٔ دانش‌آموزان | GET | http://127.0.0.1:8000/students |
| ویرایش دانش‌آموز | PUT | http://127.0.0.1:8000/students/{id} |
| حذف دانش‌آموز | DELETE | http://127.0.0.1:8000/students/{id} |

داده‌ها در یک لیست Python نگهداری می‌شوند؛ با توقف یا راه‌اندازی مجدد بک‌اند، اطلاعات پاک می‌شود.

---

## پروژهٔ دو: ثبت‌نام و ورود

پروژهٔ `signup-login` نحوهٔ ذخیرهٔ حساب‌ها در SQLite، هش کردن رمز عبور و استفاده از توکن ورود را آموزش می‌دهد.

### اجرای بک‌اند

ترمینال جدیدی باز کنید. برای اجرا هم‌زمان با پروژهٔ اول، روی پورت دیگری اجرا می‌شود:

```powershell
cd C:\Users\samadi\Downloads\farzanegan_apiLearning_session\signup-login\backend
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8001
```

آدرس‌های پروژه:

- صفحهٔ اصلی API: http://127.0.0.1:8001
- مستندات Swagger: http://127.0.0.1:8001/docs
- فایل پایگاه‌دادهٔ ساخته‌شده: `signup-login\backend\users.db`

### اجرای فرانت‌اند

فایل زیر را مستقیماً در مرورگر باز کنید:

```text
signup-login\frontend\index.html
```

می‌توانید آن را با روش Live Server یا سرور سادهٔ زیر نیز اجرا کنید:

```powershell
cd C:\Users\samadi\Downloads\farzanegan_apiLearning_session\signup-login\frontend
python -m http.server 5501
```

سپس آدرس http://127.0.0.1:5501 را باز کنید.

### نمونهٔ کارکرد

1. یک حساب با نام کاربری و رمز عبور بسازید.
2. وارد حساب شوید تا توکن دریافت کنید.
3. درخواست «پروفایل من» توکن را به شکل `Authorization: Bearer <token>` ارسال می‌کند.
4. خروج، توکن را از حافظهٔ موقت بک‌اند حذف می‌کند.

داده‌های حساب‌ها در SQLite ذخیره می‌شوند، اما توکن‌های ورود پس از راه‌اندازی مجدد سرور از بین می‌روند.

---

## توقف و اجرای مجدد

- برای توقف بک‌اند یا فرانت‌اند، پنجرهٔ ترمینال مربوطه را ببندید یا در آن `Ctrl+C` بزنید.
- برای اجرای مجدد، ابتدا `Activate.ps1` را اجرا کنید و سپس دستور `uvicorn` را بزنید.
- هر پروژه روی پورت جداگانه اجرا می‌شود تا هر دو بتوانند هم‌زمان کار کنند.

## مشاهدهٔ خطاها

- خطاهای بک‌اند در ترمینال `uvicorn` چاپ می‌شوند.
- خطاهای فرانت‌اند را در مرورگر با `F12` و تب Console ببینید.
- اگر درخواست فرستاده نشد، مطمئن شوید که بک‌اند روی پورت درست اجرا شده و آدرس‌های `API` در فایل‌های فرانت‌اند با پورت برنامه هماهنگ باشند.
