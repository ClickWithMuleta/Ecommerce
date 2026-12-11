# Ecommerce Website

[![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-092E20?style=flat-square&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=flat-square&logo=html5&logoColor=white)](https://developer.mozilla.org/en-US/docs/Web/HTML)
[![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=flat-square&logo=css3&logoColor=white)](https://developer.mozilla.org/en-US/docs/Web/CSS)
[![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=black)](https://developer.mozilla.org/en-US/docs/Web/JavaScript)
[![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)](https://www.sqlite.org/)

Mule Ecommerce is a Django-based ecommerce and account management platform. It provides a polished public storefront, secure user registration and verification, profile management, password recovery, and a staff-only administration experience for managing customer accounts.

## Features

### Customer Experience
- Register with a validated username, email address, phone number, birth date, and profile details
- Activate accounts through a time-limited email verification link
- Sign in with either username or email
- View and edit profiles, including profile pictures
- Change passwords and reset forgotten passwords
- Browse Home, About, Services, and Contact pages
- Receive Django success and error notifications

### Account and Profile Management
- Country-aware phone number validation
- Strong password validation
- Email verification and account activation status
- Optional profile information for sex, birth date, country, region, and address
- Secure profile image uploads

### Staff Administration
- Staff dashboard with user, activation, and verification statistics
- Searchable and filterable user list
- Detailed user profiles and account permissions
- Edit, delete, activate, deactivate, verify, or unverify users
- Reset passwords for managed accounts
- Enhanced Django admin integration

For more information, see [ADMIN_FEATURES.md](./ADMIN_FEATURES.md).

## Technology Stack

| Layer | Technology |
| --- | --- |
| Backend | Django 6.1 |
| Language | Python 3.13 |
| Database | SQLite (development) |
| Authentication | Django authentication and custom email activation |
| Frontend | Django templates, Bootstrap 5, Font Awesome |
| Media Handling | Pillow and Django `ImageField` |
| Email | SMTP email backend |

## Screens and Routes

| Route | Description |
| --- | --- |
| `/` | Public home page |
| `/register/` | Customer registration |
| `/login/` | Username or email login |
| `/logout/` | Sign out |
| `/activate/<uidb64>/<token>/` | Account activation |
| `/profile/` | Authenticated user profile |
| `/profile/edit/` | Edit profile details |
| `/change-password/` | Change current password |
| `/password-reset/` | Request password reset |
| `/about/` | About page |
| `/service/` | Services page |
| `/contact/` | Contact page |
| `/admin-dashboard/` | Staff dashboard |
| `/admin-users/` | Staff user management |
| `/admin/` | Django administration |

## Project Structure

```text
Ecommerce/
|-- accounts/                 # Authentication, profiles, views, and admin logic
|   |-- migrations/
|   |-- admin.py
|   |-- models.py
|   `-- views.py
|-- ecommerce_auth/           # Django project settings and URL configuration
|-- media/profile_pics/       # Uploaded profile images
|-- templates/                # Public and account-management templates
|   `-- admin/               # Staff administration templates
|-- db.sqlite3                # Local SQLite database
|-- manage.py
|-- requirements.txt
`-- README.md
```

## Getting Started

### Prerequisites

- Python 3.12 or newer
- `pip`
- A virtual environment tool

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Ecommerce
```

### 2. Create and Activate a Virtual Environment

**Windows PowerShell**

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS/Linux**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Apply Database Migrations

```bash
python manage.py migrate
```

### 5. Create a Staff Account

```bash
python manage.py createsuperuser
```

Use the Django admin or set `is_staff=True` for access to staff management routes.

### 6. Start the Development Server

```bash
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.

## Email Configuration

Account activation and password reset messages use Django's SMTP email backend.

Before sending real emails, configure a dedicated email account and app password in `ecommerce_auth/settings.py` or refactor the settings to read credentials from environment variables.

Recommended environment-variable pattern:

```env
DJANGO_SECRET_KEY=<long-random-secret>
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
EMAIL_HOST=smtp.gmail.com
EMAIL_HOST_USER=<email-address>
EMAIL_HOST_PASSWORD=<app-password>
EMAIL_PORT=587
EMAIL_USE_TLS=True
DEFAULT_FROM_EMAIL=<email-address>
```

For local UI and account-flow testing, Django's console email backend can be used temporarily:

```python
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
```

> Never commit real passwords, app passwords, API keys, or a production `SECRET_KEY` to source control.

## Database

Development data is stored in `db.sqlite3`. Django migration commands manage the schema:

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py shell
```

When switching to a production database, update `DATABASES` in `ecommerce_auth/settings.py` and add the appropriate database driver to `requirements.txt`.

## Testing

Run the Django test suite with:

```bash
python manage.py test
```

Before deploying, also run Django's system checks:

```bash
python manage.py check
```

## Media Files

Profile images are uploaded to `media/profile_pics/`. The local development server serves media files while `DEBUG=True`.

For production, store media in a persistent location or object storage and configure:

- `MEDIA_URL`
- `MEDIA_ROOT` or a storage backend
- Static/media hosting, CDN, or a reverse-proxy configuration

## Security Checklist

Before production deployment:

- Replace the development secret key and load secrets from environment variables
- Set `DEBUG=False`
- Configure a restrictive `ALLOWED_HOSTS` value
- Set secure HTTPS and cookie settings
- Add HTTPS redirect and CSRF trusted-origin configuration
- Use a production database and backup strategy
- Store media and static files outside the application runtime
- Rotate any credentials that have already been committed or exposed
- Keep Django and Python dependencies updated

## Known Scope

This repository currently emphasizes account and user-management workflows. Product catalogs, shopping carts, checkout, orders, payments, and inventory are not yet implemented for this public repo, it implemented in private repo you can full access if you are contributer.

