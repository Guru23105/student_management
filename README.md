# New Student Portal

This is a separate Django project created from the old project as a reference.

The project uses PostgreSQL database `studentdb4` with username `postgres`
and password `postgres`.

## Features

- Root URL opens the single login page.
- Staff login requires captcha and can add, view, edit, and delete students.
- Staff can click a student row to expand the submitted details under that row.
- Student login requires captcha and opens one personal details form.
- After a student submits the form, the page shows "Successfully submitted."
- Student users cannot open staff CRUD URLs.

## Run

```powershell
cd "C:\Users\Siva Guru S\OneDrive\Desktop\studnet ref\studentlist\new_student_portal"
python manage.py migrate
python manage.py create_demo_users
python manage.py runserver 8001
```

Open:

```text
http://127.0.0.1:8001/
```

Demo logins:

```text
Staff: staff / staff123 / staff@example.com
Student: student / student123 / student@example.com
```

Forgot password uses Django's console email backend for local testing. The reset link will print in the terminal where `runserver` is running.
