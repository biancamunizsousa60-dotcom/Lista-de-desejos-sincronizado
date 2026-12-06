cat << 'EOF' > build.sh
#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
EOF
chmod +x build.sh
pip freeze > requirements.txt
git add build.sh requirements.txt
git commit -m "Configurando build.sh com instalacao de dependencias e migrate"
git push