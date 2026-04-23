"""
RecipeShare Authentication Walkthrough - Full API Test Suite (Part 4 & 5)
"""
import json
import sqlite3
import requests

BASE = "http://127.0.0.1:5000"
session = requests.Session()   # keeps cookies between requests

def sep(title):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def show(resp):
    print(f"  Method : {resp.request.method}")
    print(f"  URL    : {resp.url}")
    print(f"  Status : {resp.status_code}")
    try:
        body = resp.json()
        print(f"  Body   : {json.dumps(body, indent=4)}")
    except Exception:
        print(f"  Body   : {resp.text[:200]}")
    if dict(session.cookies):
        print(f"  Session cookie present: YES")
    else:
        print(f"  Session cookie present: NO")

# ── STEP 1: Register ────────────────────────────────────────────────────
sep("STEP 1: Register  POST /auth/register")
resp = session.post(f"{BASE}/auth/register", json={
    "username": "chef1",
    "email":    "chef1@yummy.com",
    "password": "secret123"
})
show(resp)

# ── STEP 2: Login ────────────────────────────────────────────────────────
sep("STEP 2: Login  POST /auth/login")
resp = session.post(f"{BASE}/auth/login", json={
    "username": "chef1",
    "password": "secret123"
})
show(resp)

# ── STEP 3: Create 2 recipes ─────────────────────────────────────────────
sep("STEP 3a: Create Recipe 1  POST /api/recipes")
resp = session.post(f"{BASE}/api/recipes", json={
    "title": "Tomato Soup", "description": "Simple homemade tomato soup",
    "instructions": "Cook tomatoes, blend, and simmer with salt and cream.",
    "prep_time": 30
})
show(resp)

sep("STEP 3b: Create Recipe 2  POST /api/recipes")
resp = session.post(f"{BASE}/api/recipes", json={
    "title": "Garlic Bread", "description": "Crispy garlic butter bread",
    "instructions": "Slice baguette, spread garlic butter, bake at 375F for 12 mins.",
    "prep_time": 15
})
show(resp)

# ── STEP 4: View recipes while logged in ─────────────────────────────────
sep("STEP 4: View Recipes (logged in)  GET /api/recipes")
resp = session.get(f"{BASE}/api/recipes")
show(resp)

# ── STEP 5: Logout ───────────────────────────────────────────────────────
sep("STEP 5: Logout  POST /auth/logout")
resp = session.post(f"{BASE}/auth/logout")
show(resp)

# ── STEP 6: View recipes after logout ────────────────────────────────────
sep("STEP 6: View Recipes (logged OUT)  GET /api/recipes")
resp = session.get(f"{BASE}/api/recipes")
show(resp)

# ── STEP 7: Try to create while logged out ───────────────────────────────
sep("STEP 7: Create Recipe while logged OUT  POST /api/recipes")
resp = session.post(f"{BASE}/api/recipes", json={
    "title": "Scrambled Eggs", "description": "Quick breakfast",
    "instructions": "Beat eggs, cook in butter on medium heat.", "prep_time": 5
}, allow_redirects=False)
print(f"  Method : POST")
print(f"  URL    : {BASE}/api/recipes")
print(f"  Status : {resp.status_code}")
if resp.status_code == 302:
    print(f"  Redirect to: {resp.headers.get('Location')}")
    print(f"  => LOGIN REQUIRED — request was BLOCKED by @login_required")
else:
    print(f"  Body   : {resp.text[:200]}")

# ── STEP 8: Login again ──────────────────────────────────────────────────
sep("STEP 8: Login again  POST /auth/login")
resp = session.post(f"{BASE}/auth/login", json={
    "username": "chef1",
    "password": "secret123"
})
show(resp)

# ── STEP 9: Create recipe after re-login ────────────────────────────────
sep("STEP 9: Create recipe after re-login  POST /api/recipes")
resp = session.post(f"{BASE}/api/recipes", json={
    "title": "Scrambled Eggs", "description": "Quick breakfast",
    "instructions": "Beat eggs, cook in butter on medium heat.", "prep_time": 5
})
show(resp)

# ── PART 5: Database inspection ──────────────────────────────────────────
sep("PART 5: Inspect the Database  (SQLite)")
conn = sqlite3.connect('instance/app.db')
c = conn.cursor()
print("\n  --- users table ---")
c.execute("SELECT id, username, email, password_hash FROM users")
for row in c.fetchall():
    uid, uname, email, pw_hash = row
    print(f"  id={uid}  username={uname}  email={email}")
    print(f"  password_hash = {pw_hash[:60]}...")
    print(f"  Hash length   = {len(pw_hash)} chars")
    plain = not (pw_hash.startswith('pbkdf2') or pw_hash.startswith('scrypt') or pw_hash.startswith('$'))
    print(f"  Plain-text?   = {'YES (INSECURE!)' if plain else 'NO - securely hashed (PASS)'}")

print("\n  --- recipes table ---")
c.execute("SELECT id, title, user_id FROM recipes")
for row in c.fetchall():
    print(f"  id={row[0]}  title={row[1]}  user_id={row[2]}")
conn.close()

print("\n" + "=" * 60)
print("  ALL TESTS COMPLETE!")
print("=" * 60)
