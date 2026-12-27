# Локальная активация обычного профиля, без изменения существующих записей.
import json, re, sqlite3, sys
name, digest = json.loads(sys.stdin.buffer.readline(256))
if not re.fullmatch('mt[a-f0-9]{24}',name) or not re.fullmatch(r'\$2y\$\d\d\$[./A-Za-z0-9]{53}',digest):
    sys.exit(1)
email = name+'@mt.invalid'
with sqlite3.connect('file:/run/mt-trek-db/travel.db?mode=rw',uri=True) as db:
    db.execute("INSERT INTO users(username,email,password_hash,role) VALUES(?,?,?,'user') ON CONFLICT(username) DO NOTHING",(name,email,digest))
    if not db.execute("SELECT id FROM users WHERE username=? AND email=? AND role='user'",(name,email)).fetchone():
        sys.exit(1)
print('ok')
