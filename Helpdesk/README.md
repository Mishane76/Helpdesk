# Helpdesk - TicketovacĂ­ SystĂ©m

ProfesionĂˇlnĂ­ helpdesk systĂ©m postavenĂ˝ na **Django 5** + **Django REST Framework**.

## đźš€ RychlĂ˝ Start

### PoĹľadavky
- Python 3.10+
- pip

### Instalace

```bash
# Instalace zĂˇvislostĂ­
pip install -r requirements.txt

# Migrace databĂˇze
python manage.py migrate

# Inicializace test dat
python manage.py init_data

# SpuĹˇtÄ›nĂ­ serveru
python manage.py runserver
```

Server bÄ›ĹľĂ­ na http://localhost:8000

## đź“Š Test ĂšÄŤty

| Role | Username | Heslo |
|------|----------|-------|
| Klient | `client1` | `password123` |
| Technik | `technician1` | `password123` |
| Admin | `admin1` | `admin123` |

## đź“š Funkce

### KlientskĂ˝ portĂˇl
- VytvĂˇĹ™enĂ­ a sledovĂˇnĂ­ ticketĹŻ
- Komunikace prostĹ™ednictvĂ­m messageĹŻ
- PĹ™Ă­lohy (dokumenty, obrĂˇzky)
- PĹ™ehled svĂ˝ch ticketĹŻ

### Technik/Admin
- PĹ™ebĂ­rĂˇnĂ­ ticketĹŻ
- ZmÄ›na priorit a statusĹŻ
- OdpovĂ­dĂˇnĂ­ klientĹŻm
- Admin panel (Django Admin)
- Statistiky a vĂ˝kony

### API
- REST API s JWT autentifikacĂ­
- Fulltext vyhledĂˇvĂˇnĂ­
- FiltrovĂˇnĂ­ ticketĹŻ
- KompletnĂ­ dokumentace na `/api/`

## đźŽ¨ Vzhled

| Prvek | Barva |
|-------|-------|
| PrimĂˇrnĂ­ | `#6C5CE7` (fialovĂˇ) |
| Akcent | `#FF7675` (oranĹľovĂˇ) |
| SekundĂˇrnĂ­ | `#55E6C1` (tyrkysovĂˇ) |
| TmavĂ© | `#2F3640` (ĹˇedĂˇ) |

Font: **Amulya** (Google Fonts)

## đź“ Struktura Projektu

```
helpdesk/
â”śâ”€â”€ core/                    # Django settings & main config
â”śâ”€â”€ apps/
â”‚   â”śâ”€â”€ users/              # Custom user model
â”‚   â”śâ”€â”€ tickets/            # Ticket models & business logic
â”‚   â””â”€â”€ api/                # REST API endpoints
â”śâ”€â”€ templates/              # HTML templates
â”śâ”€â”€ static/                 # CSS, JS,Images
â”śâ”€â”€ manage.py
â””â”€â”€ requirements.txt
```

## đź”— URLs

### Frontend
- `/` - DomovskĂˇ strĂˇnka
- `/login/` - PĹ™ihlĂˇĹˇenĂ­
- `/register/` - Registrace
- `/dashboard/` - Role-based dashboard
- `/tickets/` - PĹ™ehled ticketĹŻ
- `/tickets/create/` - NovĂ˝ ticket
- `/tickets/<id>/` - Detail ticketu
- `/admin/` - Django admin

### API
- `/api/` - API root
- `/api/auth/login` - PĹ™ihlĂˇĹˇenĂ­
- `/api/auth/register` - Registrace
- `/api/tickets` - ĐˇĐżĐ¸ŃĐľĐş/vytvoĹ™enĂ­ ticketĹŻ
- `/api/tickets/<id>` - Detail ticketu
- `/api/tickets/<id>/reply` - PĹ™idat message
- `/api/search?q=` - VyhledĂˇvĂˇnĂ­

## âš™ď¸Ź Konfigurace

### DatabĂˇze

**Development:** SQLite (pĹ™ednastaven)  
**Production:** PostgreSQL - vytvoĹ™te `.env` soubor:

```env
DEBUG=0
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# PostgreSQL (pokud pouĹľĂ­vĂˇte)
POSTGRES_DB=helpdesk
POSTGRES_USER=helpdesk
POSTGRES_PASSWORD=your-password
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
```

KopĂ­rujte `.env.example` â†’ `.env` a upravte.

### Email

AktuĂˇlnÄ› je nastaveno na console backend (pro vĂ˝voj).  
Pro produkci upravte v `.env`:

```env
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=1
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

## đź§Ş VĂ˝voj

```bash
# Spustit server v debug mĂłdu
python manage.py runserver

# VytvoĹ™it superuser
python manage.py createsuperuser

# Spustit testy (pokud existujĂ­)
python manage.py test

# ShromĂˇĹľdit statickĂ© soubory
python manage.py collectstatic
```

## đź“¦ PoĹľadovanĂˇ BalĂ­ÄŤka

- **Django** - Web framework
- **djangorestframework** - REST API
- **djangorestframework-simplejwt** - JWT auth
- **django-filter** - FiltrovĂˇnĂ­
- **django-cors-headers** - CORS support
- **Pillow** - Image handling
- **whitenoise** - Static files (production)
- **gunicorn** - Production server (opt.)

## đź” BezpeÄŤnost

- [x] CSRF protection
- [x] Password validation
- [x] JWT authentication
- [x] Role-based access control
- [x] Permission checking
- [x] SQL injection prevention (Django ORM)
- [ ] Rate limiting (can be added)
- [ ] 2FA (can be added)

## đź“ť PoznĂˇmky

- Projekt je pĹ™ipraven pro vĂ˝voj i production
- Database je SQLite pro development
- Pro production pouĹľijte PostgreSQL + Gunicorn + Nginx
- Viz .env.example pro konfiguraci

## đź“§ Support

Pro otĂˇzky nebo chyby otevĹ™ete Issue v repozitĂˇĹ™i.

---

**VytvoĹ™eno:** 2026  
**Verze:** 1.0
