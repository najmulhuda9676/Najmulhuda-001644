# Job 02 - Green Life Clinic

Rename folder to Job_2_YourName_YourID. Open a terminal in that folder.
Use Python 3.10+ and install the packages in an isolated environment (Windows CMD):

```bat
py -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python manage.py check
python manage.py migrate
python manage.py loaddata sample
python manage.py createsuperuser
python manage.py collectstatic --noinput
python manage.py test
python manage.py runserver
```

Open http://127.0.0.1:8000/ and visit /doctors/ and /enquiry/.
The supplied logo is a placeholder; replace static/clinic/logo.svg (or change the base template image path) with the assessor-provided logo. Bootstrap CDN requires internet; use downloaded local Bootstrap files if offline.

For Job 02, use /admin/, /register/, /login/, /staff/doctors/, /appointments/new/ and /staff/appointments/. The fixture is a sample-only database export, not a backup of actual exam activity. After demonstration stop the server and run `python manage.py dumpdata --exclude contenttypes --exclude auth.permission --indent 2 -o backup.json`. Run the shell_commands.txt commands on a fresh database instead of loading sample, or use just the temporary CRUD/query portion after loaddata. Department floors 1 and 2 are assumed. Do not put real patient data or credentials in public repositories.

## Submission
Exclude .venv, caches, credentials and collected static copies; keep source static assets and migrations. ZIP the renamed project folder. Follow PPE/OHS, submit to the assessor, shut down and clean the workstation.

Verification status: Python source parsed for syntax; runtime tests have not been executed because Django dependencies could not be installed in the preparation environment. Run the included tests locally before submitting.
