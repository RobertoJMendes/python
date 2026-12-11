TZ=America/Sao_Paulo
PORT=8080
NODE_ENV=development

DB_USER=root
DB_PASS=654321
DB_BASE=clkpy
DB_HOST=localhost
DB_DIALECT=mysql

python -m venv venv
venv\Scripts\activate

type nul > database.py && type nul > models.py && type nul > schemas.py && type nul > routes.py
