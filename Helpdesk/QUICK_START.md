# 📖 Quick Reference - Helpdesk

## Spuštění projektu

### 1️⃣ Instalace
```bash
# Virtualenv
python3 -m venv venv
source venv/bin/activate

# Balíčky
pip install -r requirements.txt

# Databáze
python manage.py migrate

# Test data
python manage.py init_data
```

### 2️⃣ Spuštění
```bash
python manage.py runserver
# http://localhost:8000
```

### 3️⃣ Přihlášení
| Role | User | Pass |
|------|------|------|
| 👤 Klient | client1 | password123 |
| 👨‍💼 Technik | technician1 | password123 |
| 👨‍💼 Admin | admin1 | admin123 |

---

## Struktura URL

```
/                      - Домашняя страница
/login/                - Přihlášení
/register/             - Registrace
/logout/               - Odhlášení
/dashboard/            - Panel (role-based)
/tickets/              - Seznam tiketů
/tickets/create/       - Nový tiket
/tickets/{id}/         - Detail tiketu
/tickets/{id}/edit/    - Úprava tiketu
/admin/                - Django admin
/api/                  - API root
```

---

## API Endpoints

### Autentizace
```bash
POST   /api/auth/login              # Přihlášení
POST   /api/auth/register           # Registrace
POST   /api/auth/refresh            # Nový token
```

### Tikety
```bash
GET    /api/tickets                 # Seznam
POST   /api/tickets                 # Vytvoření
GET    /api/tickets/{id}            # Detail
PUT    /api/tickets/{id}            # Úprava
POST   /api/tickets/{id}/reply      # Zpráva
POST   /api/tickets/{id}/attachments # Příloha
GET    /api/tickets/{id}/history    # Historie
```

### Ostatní
```bash
GET    /api/technicians             # Technici
GET    /api/search?q=               # Vyhledávání
```

---

## Příkazy manage.py

```bash
python manage.py runserver            # Dev server
python manage.py migrate               # Migrace DB
python manage.py makemigrations        # Vytvoří migrations
python manage.py createsuperuser       # Superuser
python manage.py init_data            # Test data ✨
python manage.py collectstatic        # Prod static files
python manage.py shell                # Python shell
python manage.py dbshell              # DB shell
```

---

## Konfigurační soubory

| Soubor | Účel |
|--------|------|
| `.env` | Environment variables (vytvoř ze `.env.example`) |
| `core/settings.py` | Django settings |
| `requirements.txt` | Python dependencies |
| `nginx/helpdesk.conf` | Nginx konfigurace |
| `helpdesk.service` | Systemd service |
| `INSTALLATION.md` | Detailní install guide |

---

## Databázové modely

```
User
├── Role: CLIENT, TECHNICIAN, ADMIN
├── Email, username, password

Category
├── Name, description

Ticket
├── Title, description
├── Priority: LOW, MEDIUM, HIGH, URGENT
├── Status: OPEN, ASSIGNED, RESOLVED, CLOSED
├── Dates: created_at, updated_at, resolved_at

TicketMessage
├── Message, created_at
├── Related: ticket, user

Attachment
├── File, created_at
├── Related: ticket or message

TicketHistory
├── Field changes tracking
├── Old/new values
```

---

## Barvy

```css
--primary: #6C5CE7      /* Primární fialová */
--accent: #FF7675       /* Akcent červená */
--secondary: #55E6C1    /* Sekundární tyrkysová */
--dark: #2F3640         /* Tmavě šedá */
--bg: #f7f7fb           /* Světlé pozadí */
```

---

## Soubory k úpravě

### Nový tiket
1. Vytvořit model v `apps/tickets/models.py`
2. Vytvořit serializer v `apps/api/serializers.py`
3. Vytvořit view v `apps/api/views.py`
4. Přidat URL v `apps/api/urls.py`
5. Registrovat v `apps/tickets/admin.py`

### Nový template
1. Vytvořit v `templates/`
2. Extend `base.html`
3. Přidat view v `core/views.py`
4. Přidat URL v `core/urls.py`

### Nový CSS
1. Přidat do `<style>` v `templates/base.html`
2. Dodržet barvy z `:root`

---

## Deployment-specifické příkazy

```bash
# Collect static files
python manage.py collectstatic --noinput

# Systemd
sudo systemctl start helpdesk
sudo systemctl stop helpdesk
sudo systemctl restart helpdesk
sudo systemctl status helpdesk
sudo systemctl enable helpdesk

# Nginx
sudo systemctl reload nginx
sudo nginx -t

# SSL (Let's Encrypt)
sudo certbot --nginx -d sedloo.cz
sudo certbot renew

# Logs
sudo tail -f /var/log/nginx/helpdesk_access.log
sudo journalctl -u helpdesk -f
```

---

## Tipy & Triky

### Vytvoření superuser
```bash
python manage.py createsuperuser
```

### Reset databáze (VÝVOJ)
```bash
rm db.sqlite3
python manage.py migrate
python manage.py init_data
```

### PostgreSQL (PRODUKCE)
```bash
# Connection string v .env:
DATABASE_URL=postgresql://user:password@localhost:5432/helpdesk
```

### Redis cache (OPTIONAL)
```python
# settings.py
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
    }
}
```

### Debug mode
```python
# .env
DEBUG=1  # Development
DEBUG=0  # Production
```

---

## Bezpečnostní checklist

- [ ] Change SECRET_KEY v .env
- [ ] DEBUG=0 na production
- [ ] ALLOWED_HOSTS nastavit
- [ ] SSL/TLS aktivován
- [ ] CSRF_TRUSTED_ORIGINS nastavena
- [ ] Email notifikace nastaveny
- [ ] Database backupy naplánované
- [ ] Logs monitorovány
- [ ] Security headers kontrolovány

---

## Troubleshooting

| Problém | Řešení |
|---------|--------|
| Import error | Zmigrac venv, zainstaluj requirements.txt |
| Database error | Spusť `python manage.py migrate` |
| Static files nenačítají | Spusť `python manage.py collectstatic` |
| 404 na API | Zkontroluj `apps/api/urls.py` |
| Nginx 502 | Zkontroluj gunicorn: `sudo journalctl -u helpdesk` |
| SSL error | Zkontroluj certifikáty: `sudo certbot certificates` |

---

## Užitečné odkazy

- 📚 [Django docs](https://docs.djangoproject.com/)
- 🔗 [DRF docs](https://www.django-rest-framework.org/)
- 🐘 [PostgreSQL](https://www.postgresql.org/)
- 🌐 [Nginx](https://nginx.org/)
- 🔐 [Let's Encrypt](https://letsencrypt.org/)
- 🚀 [Gunicorn](https://gunicorn.org/)

---

## Kontakt & Support

- 📧 Email: petr@example.com
- 🌐 Web: https://sedloo.cz
- 📖 Docs: Viz `INSTALLATION.md`

---

**Vytvořeno**: Únor 2026  
**Verze**: 1.0.0  
**Status**: Production Ready ✅
