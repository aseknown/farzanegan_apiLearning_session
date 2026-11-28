# وارد کردن ابزارهای لازم برای ساخت API و بررسی داده‌ها
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

# ساخت نمونهٔ اصلی برنامهٔ FastAPI
app = FastAPI(title="Student CRUD API")

# تنظیم CORS اجازه می‌دهد صفحهٔ HTML از یک آدرس دیگر با این API ارتباط بگیرد.
# مقدار ستاره یعنی همهٔ آدرس‌ها مجاز هستند؛ این تنظیم فقط برای تمرین آموزشی است.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# این لیست نقش پایگاه‌دادهٔ موقت را دارد و با هر راه‌اندازی مجدد پاک می‌شود.
students = []
# شمارندهٔ شناسهٔ دانش‌آموزان؛ قبل از افزودن دانش‌آموز، مقدار آن را افزایش می‌دهیم.
next_id = 1


class Student(BaseModel):
    """مدل Pydantic داده‌های ارسال‌شده در درخواست POST یا PUT را بررسی می‌کند."""
    name: str
    age: int
    email: str


@app.get("/")
def root():
    """آدرس اصلی برای بررسی سالم بودن سرور."""
    return {"message": "Student CRUD API is running. Open /docs to try the endpoints."}


@app.post("/students")
def create_student(student: Student):
    """ایجاد دانش‌آموز جدید با HTTP POST."""
    global next_id
    new_student = {"id": next_id, **student.model_dump()}
    students.append(new_student)
    next_id += 1
    return new_student


@app.get("/students")
def get_students():
    """خواندن تمام دانش‌آموزان با HTTP GET."""
    return students


@app.put("/students/{student_id}")
def update_student(student_id: int, student: Student):
    """به‌روزرسانی دانش‌آموزی که شناسهٔ آن به آدرس داده شده است."""
    for existing in students:
        if existing["id"] == student_id:
            existing.update(student.model_dump())
            return existing
    raise HTTPException(status_code=404, detail="Student not found")


@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    """حذف دانش‌آموز با HTTP DELETE."""
    for existing in students:
        if existing["id"] == student_id:
            students.remove(existing)
            return {"message": "Student deleted"}
    raise HTTPException(status_code=404, detail="Student not found")
