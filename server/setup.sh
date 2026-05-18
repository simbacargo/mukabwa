#!/usr/bin/env bash
# =============================================================================
# Mukabwa Farm Management System — Development Setup Script
# =============================================================================
set -e

echo ""
echo "🌾  Mukabwa Farm Management System — Setup"
echo "==========================================="

# 1. Virtual environment
if [ ! -d "venv" ]; then
  echo "→ Creating virtual environment..."
  python3 -m venv venv
fi

source venv/bin/activate
echo "→ Virtual environment active: $(which python)"

# 2. Dependencies
echo "→ Installing Python dependencies..."
pip install --upgrade pip -q
pip install -r requirements.txt -q
echo "✓ Dependencies installed."

# 3. Environment file
if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "✓ .env created from .env.example — review it before production use."
else
  echo "→ .env already exists, skipping."
fi

# 4. Migrations
echo "→ Running database migrations (SQLite)..."
python manage.py makemigrations livestock production feed staff sales expenses vegetables veterinary dashboard
python manage.py migrate
echo "✓ Database ready."

# 5. Create superuser (interactive)
echo ""
echo "→ Creating admin superuser (you will be prompted)..."
python manage.py createsuperuser --noinput \
  --username admin \
  --email admin@mukabwafarm.co.tz 2>/dev/null || true

# 6. Static files
echo "→ Collecting static files..."
python manage.py collectstatic --noinput -v 0
echo "✓ Static files collected."

# 7. Load seed data
echo "→ Loading sample data..."
python manage.py loaddata seed_data.json 2>/dev/null || echo "  (no seed_data.json yet — run python manage.py seed_farm to generate)"

echo ""
echo "==========================================="
echo "✅  Setup complete!"
echo ""
echo "  Start the dev server:"
echo "    source venv/bin/activate"
echo "    python manage.py runserver"
echo ""
echo "  Admin panel:    http://127.0.0.1:8000/admin/"
echo "  Dashboard:      http://127.0.0.1:8000/dashboard/"
echo ""
echo "  Default admin password:  set via 'python manage.py changepassword admin'"
echo "==========================================="
