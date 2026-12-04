# Local PostgreSQL development

Django reads the ignored `api/.env` through its existing `DATABASE_URL`
setting. After the local cutover, that file points at `florisa_dev` on
`127.0.0.1:5433`. Keep it private. The Docker credential file is
`$env:USERPROFILE\florisa-postgres.env`.

Run these commands from the repository root in PowerShell. The connectivity check runs before Django
starts serving requests. An absent, incorrect or unavailable PostgreSQL
configuration stops startup.

```powershell
$postgresEnv = Join-Path $env:USERPROFILE 'florisa-postgres.env'
if (-not (Test-Path -LiteralPath $postgresEnv -PathType Leaf)) { throw 'PostgreSQL environment file is missing.' }
Remove-Item Env:FLORISA_POSTGRES_PASSWORD -ErrorAction SilentlyContinue
docker compose --env-file "$postgresEnv" -f .\compose.postgres.yml up -d --wait postgres
if ($LASTEXITCODE -ne 0) { throw 'Local PostgreSQL failed to start.' }

# Let the ignored api/.env supply DATABASE_URL in this terminal.
Remove-Item Env:DATABASE_URL -ErrorAction SilentlyContinue
$verifyPostgres = @'
from django.db import DatabaseError, connection
cfg = connection.settings_dict
expected = ("django.db.backends.postgresql", "127.0.0.1", "5433", "florisa_dev")
actual = tuple(str(cfg[key]) for key in ("ENGINE", "HOST", "PORT", "NAME"))
if actual != expected or not cfg["PASSWORD"]:
    raise SystemExit("Local PostgreSQL DATABASE_URL is missing or incorrect.")
try:
    with connection.cursor() as cursor:
        cursor.execute("SELECT current_database()")
        if cursor.fetchone() != ("florisa_dev",):
            raise SystemExit("Connected to an unexpected database.")
except DatabaseError:
    raise SystemExit("Could not connect to local PostgreSQL. Check Docker and the local credentials.") from None
print("Django is connected to local PostgreSQL at 127.0.0.1:5433/florisa_dev.")
'@
& .\api\.venv\Scripts\python.exe -B .\api\manage.py shell -c $verifyPostgres
if ($LASTEXITCODE -ne 0) { throw 'PostgreSQL verification failed. Django was not started.' }
& .\api\.venv\Scripts\python.exe -B .\api\manage.py runserver 127.0.0.1:8000
```

In DBeaver, use the PostgreSQL driver, host `127.0.0.1`, port `5433`,
database `florisa_dev`, schema `public` and username `florisa`. Use the
password from the external environment file.

## Cutover evidence

The private cutover backup holds the SQLite snapshot, source checksum,
pre-cutover local environment and per-table reconciliation.
Product-name ordering follows PostgreSQL's `en_US.utf8` collation. The
name-sorted response contains the same records as SQLite, and PostgreSQL's
`C` collation reproduces the SQLite order in the verification query.

## Switch back to SQLite

1. Stop local Django and any background writers. If PostgreSQL has received
   writes since cutover, snapshot it before switching and reconcile those
   changes if they are needed in SQLite. Orders, inventory, logins and other
   PostgreSQL-only changes will be absent when the old SQLite file is active.
2. Set only `DATABASE_URL=` in the ignored `api/.env`. The previous settings
   are available in the private `api-env-before-cutover` file. Clear any
   inherited `DATABASE_URL` in the terminal.
3. Before starting Django, verify that the effective engine is
   `django.db.backends.sqlite3` and that the file resolves to the retained
   `api/db.sqlite3`. The PostgreSQL startup commands above deliberately stop
   when SQLite is configured. Start Django separately for an intentional
   SQLite rollback.
