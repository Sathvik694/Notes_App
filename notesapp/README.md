# 📝 NoteVault — Django Notes Application

A production-ready, full-stack notes application built with **Django** and a beautiful **dark purple UI**.

---

## ✨ Features

| Feature | Details |
|---|---|
| 🔐 Authentication | Signup, Login, Logout with secure sessions |
| 📝 Rich Text Notes | Bold, italic, headings, lists, code blocks via Quill.js |
| 📌 Pin Notes | Pin important notes to the top |
| 🗂️ Categories | Color-coded categories per user |
| 🏷️ Tags | Flexible comma-separated tagging system |
| 🔍 Search | Full-text search across title, content, tags |
| ⏰ Reminders | Set date/time reminders on notes |
| 🗄️ Archive | Archive notes without deleting them |
| 🌙 Dark/Light Mode | Toggle with persistence via localStorage |
| 📱 Responsive | Mobile-first, fully responsive design |
| ⚡ CRUD | Create, Read, Update, Delete notes |
| 🛡️ Admin Panel | Full Django admin support |

---

## 🗂️ Project Structure

```
notesapp/
├── manage.py
├── requirements.txt
├── db.sqlite3              ← Auto-created on first migrate
│
├── notesapp/               ← Django project settings
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── notes/                  ← Main application
│   ├── __init__.py
│   ├── admin.py            ← Admin panel config
│   ├── auth_urls.py        ← Login/signup/logout URLs
│   ├── forms.py            ← All form classes
│   ├── models.py           ← Note, Category, Tag models
│   ├── urls.py             ← App URL patterns
│   ├── views.py            ← All view functions
│   │
│   ├── migrations/
│   │   ├── __init__.py
│   │   └── 0001_initial.py
│   │
│   └── templates/
│       └── notes/
│           ├── base.html               ← Master template (sidebar + topbar)
│           ├── dashboard.html          ← Main notes dashboard
│           ├── note_form.html          ← Create / Edit note
│           ├── note_detail.html        ← Single note view
│           ├── note_confirm_delete.html
│           ├── categories.html         ← Categories list
│           ├── category_form.html
│           ├── category_confirm_delete.html
│           ├── auth/
│           │   ├── login.html
│           │   └── signup.html
│           └── partials/
│               └── note_card.html      ← Reusable card component
│
└── static/
    ├── css/
    │   └── main.css        ← Full design system (dark purple theme)
    └── js/
        └── main.js         ← Sidebar, dark mode, animations
```

---

## 🚀 Quick Setup (5 Minutes)

### Prerequisites
- Python 3.9+ installed
- pip package manager

### Step 1 — Clone / Download the Project

```bash
# If using git:
git clone <your-repo-url>
cd notesapp

# Or just navigate to the project folder:
cd notesapp
```

### Step 2 — Create a Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it:
# On Windows:
venv\Scripts\activate

# On macOS / Linux:
source venv/bin/activate
```

### Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Apply Database Migrations

```bash
python manage.py migrate
```

This creates `db.sqlite3` (your local database) automatically.

### Step 5 — Create a Superuser (for Admin panel)

```bash
python manage.py createsuperuser
# Follow prompts to set username, email, password
```

### Step 6 — Collect Static Files (optional for dev)

```bash
python manage.py collectstatic --noinput
```

### Step 7 — Run the Development Server

```bash
python manage.py runserver
```

### Step 8 — Open in Browser

| URL | Page |
|---|---|
| http://127.0.0.1:8000/ | Dashboard (login required) |
| http://127.0.0.1:8000/auth/signup/ | Create account |
| http://127.0.0.1:8000/auth/login/ | Login |
| http://127.0.0.1:8000/admin/ | Django admin panel |

---

## 📦 Database Models

### Note
| Field | Type | Description |
|---|---|---|
| `title` | CharField(255) | Note title |
| `content` | TextField | HTML content from rich editor |
| `user` | ForeignKey(User) | Owner |
| `category` | ForeignKey(Category) | Optional category |
| `tags` | ManyToMany(Tag) | Flexible tags |
| `is_pinned` | BooleanField | Pin to top |
| `is_archived` | BooleanField | Soft archive |
| `reminder` | DateTimeField | Optional reminder |
| `created_at` | DateTimeField | Auto timestamp |
| `updated_at` | DateTimeField | Auto timestamp |

### Category
| Field | Type | Description |
|---|---|---|
| `name` | CharField(100) | Display name |
| `color` | CharField(7) | Hex color code |
| `user` | ForeignKey(User) | Owner |

### Tag
| Field | Type | Description |
|---|---|---|
| `name` | CharField(50) | Tag label (lowercased) |
| `user` | ForeignKey(User) | Owner |

---

## 🔗 URL Reference

```
GET  /                          → Dashboard
GET  /notes/new/                → Create note form
GET  /notes/<id>/               → View note
GET  /notes/<id>/edit/          → Edit note
POST /notes/<id>/delete/        → Delete note
POST /notes/<id>/pin/           → Toggle pin
POST /notes/<id>/archive/       → Toggle archive

GET  /categories/               → List categories
GET  /categories/new/           → Create category
GET  /categories/<id>/edit/     → Edit category
POST /categories/<id>/delete/   → Delete category

GET  /auth/login/               → Login page
GET  /auth/signup/              → Signup page
GET  /auth/logout/              → Logout

GET  /admin/                    → Django admin
```

---

## 🎨 UI / Design

- **Font**: Syne (headings) + DM Sans (body)
- **Icons**: Font Awesome 6
- **Rich Editor**: Quill.js (snow theme, dark-styled)
- **Theme**: Dark purple (`#7C3AED` brand purple on `#0a0a0f` background)
- **Light mode**: Toggle persisted via localStorage

---

## ⚙️ Configuration

To configure for production, edit `notesapp/settings.py`:

```python
DEBUG = False
SECRET_KEY = os.environ.get('SECRET_KEY')  # Use env variable
ALLOWED_HOSTS = ['yourdomain.com']
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Django 4.2 |
| Database | SQLite (default) / PostgreSQL (production) |
| Frontend | Django Templates + Vanilla JS |
| Rich Text | Quill.js |
| Icons | Font Awesome 6 |
| Fonts | Google Fonts (Syne, DM Sans) |
| Auth | Django built-in auth system |

---

## 📄 License

MIT License — free to use and modify.
