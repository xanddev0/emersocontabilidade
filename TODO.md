# TODO - Controlled Admin Auto-Reset on Startup

## Approved Plan Breakdown
- [x] Update TODO.md with new plan
- [x] 1. Create beck-end/.env with ADMIN_FORCE_RESET=true
- [x] 2. Edit beck-end/main.py:
  - Add import sqlite3
  - Update _seed_admin() to use ADMIN_FORCE_RESET flag for force reset (delete + insert)
  - Normalize email in login_admin()
- [ ] 3. Run: cd beck-end && uvicorn main:app --reload
- [ ] 4. Test login at http://localhost:8000/login.html with emerson.contador.assessoria@gmail.com / ED48e12ED%
- [ ] 5. After test, set ADMIN_FORCE_RESET=false in .env
- [ ] 6. Deploy/update .env in prod without force_reset

## Commands to run after edits:
cd beck-end && pip install -r requirements.txt --upgrade
cd beck-end && uvicorn main:app --reload --host 0.0.0.0 --port 8000

Note: DB (despesas.db) auto-created in beck-end/. No database.py found, reset uses direct sqlite3.

