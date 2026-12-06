#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
python manage.py shell -c "import os; from django.conf import settings; from django.contrib.sites.models import Site; from allauth.socialaccount.models import SocialApp; site_id = getattr(settings, 'SITE_ID', 2); site, _ = Site.objects.update_or_create(id=site_id, defaults={'domain': 'lista-de-desejos-sincronizado.onrender.com', 'name': 'Lista de Desejos'}); fb, _ = SocialApp.objects.update_or_create(provider='facebook', defaults={'name': 'Meta / Facebook', 'client_id': '1351627987021439', 'secret': os.environ.get('META_APP_SECRET', '')}); fb.sites.add(site); gg, _ = SocialApp.objects.update_or_create(provider='google', defaults={'name': 'Google', 'client_id': os.environ.get('GOOGLE_CLIENT_ID', ''), 'secret': os.environ.get('GOOGLE_CLIENT_SECRET', '')}); gg.sites.add(site); print('SocialApps configurados no Site ID:', site.id)"
