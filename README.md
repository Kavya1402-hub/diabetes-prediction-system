# AI and Blockchain-Based Diabetes Prediction System
Student project. A screening estimate, not a diagnosis.

## Two versions in this repository

**Full application (root folder):** Django app with login, encrypted records,
PDF reports and blockchain verification. Runs locally; see Setup below.

**Online demo (`web/` folder):** [Try it here](https://diabetes-prediction-system-web.vercel.app/).
A simplified, separate page with a random forest model. It has no login,
reports, encryption or blockchain, so its results can differ from the full app.

Both are learning projects, not medical tools. The full app's model missed
about half of the diabetes cases in testing.

## Setup (Windows PowerShell, Python 3.12, Node 20+)
```powershell
py -3.12 -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -c "import secrets;print(secrets.token_urlsafe(50))"                      # DJANGO_SECRET_KEY
python -c "import os,base64;print(base64.urlsafe_b64encode(os.urandom(32)).decode())"  # DATA_KEY
python -m ml.train
```
In a second terminal, from the project folder:
```powershell
npx ganache@7.9.2 --server.host 127.0.0.1 --wallet.deterministic --database.dbPath chain
```
Then:
```powershell
python -m blockchain.deploy      # put the printed address in .env
python manage.py migrate
python manage.py runserver
python manage.py test predictions
```
Open http://127.0.0.1:8000, sign up, run a prediction, open Verify, download the PDF.

## GitHub
```powershell
git init; git add .; git commit -m "Initial commit"; git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPO.git
git push -u origin main
```
