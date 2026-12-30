# What changed, and what you can learn from it

Newest first. Each part says what changed, why, which files, and one idea to learn.
To see the exact lines of a change, use Git: `git log` shows the list, `git show` shows the last one.

## 2026-12-30: Business rules

**What:** one document with every rule of the school, and which ones the system checks.
**Files:** `BUSINESS_RULES.md` (new), `README.md`, `GUIDE.md`
**Learn:** a **business rule** says how the school works, not how the code works. "A student pays before joining a
class" is a business rule. Write it in normal words, so the boss can say if it is right.

## 2026-12-30: Whole project checked

**What:** problems found by reading all the code and opening every page.

| Problem | Now | File |
|---|---|---|
| Searching `012 345 678` found nobody, so staff could register the same student twice | Spaces and dashes do not matter | `views.py`, `serializers.py`, `TeachersPage.vue` |
| After an admin deleted a wrong payment, a student moved to another building stayed in the old building's class | They leave the class | `serializers.py` |
| After the login ended by itself, **Log out** showed an error and did nothing | It opens the login page | `views.py`, `main.js` |
| A class with 10 students could get a limit of 5 | Refused, with a message | `serializers.py` |
| One wrong click removed a level or a class | It asks first | `SetupPage.vue`, `ClassPage.vue` |
| A refused level name stayed in the box | The old name comes back | `SetupPage.vue` |
| Closing the payment box while it was saving could stop the payment halfway | The payment finishes | `PaymentsPage.vue` |
| The class page and the intake at the top could be different | They stay the same | `ClassPage.vue` |

**Also:** payments in `/admin/` can be searched by student name or phone.
**Learn:** write a test that fails **before** you fix a problem. It proves the problem is real, and that your fix works.

## 2026-12-30: A test website on Vercel

**What:** the project can run on Vercel, with an online database at TiDB Cloud.
**Why:** friends and the team can test it from anywhere, when no one's computer is on.
**Files:** `VERCEL.md`, `vercel.json`, `backend/config/vercel.py`, `backend/vercel_build.py`,
`backend/requirements-vercel.txt`, `backend/.python-version` (all new), and the end of `backend/config/settings.py`
**New packages, only on Vercel:** PyMySQL talks to the database, because Vercel cannot install `mysqlclient`.
django-tidb teaches Django about TiDB.
**Learn:** "works like MySQL" does not mean "the same". TiDB makes search care about capital letters, so `sokha`
did not find `Sokha`. Two tests found this. `COLLATE` in `vercel_build.py` fixes it. Run the tests on the database you will use.

## 2026-12-30: Working as a team

**What:** a guide for inviting people, setting up a new computer, and sharing changes safely.
**Why:** more than one person will change the code.
**Files:** `TEAM.md` (new), `README.md`
**Learn:** `npm install` can change `package-lock.json`, but `npm ci` installs exactly what the file says.
In a team, use `npm ci`, so everyone has the same packages.

## 2026-12-30: A friend in another place can try it

**What:** one command makes a temporary `https` link to a practice copy of the system.
**Why:** the Wi-Fi script works only inside one Wi-Fi.
**Files:** `share-online.ps1` (new), `preview` in `frontend/vite.config.js`, `README.md`, `GUIDE.md`
**New tool:** `cloudflared`, a free program from Cloudflare. It is installed on the computer, not in the project.
**Learn:** this is called a **tunnel**. Your computer calls Cloudflare first, and visitors come back through that
call, so you don't open your router. The practice copy has its own database, `coerr_demo`. Sharing a copy is
safer than sharing the real thing.

## 2026-12-29: Staff can practise on their own device

**What:** one command shares the system with devices on the same Wi-Fi.
**Why:** staff should try it on their own computer or phone before the school starts using it.
**Files:** `share-wifi.ps1` (new), `preview` in `frontend/vite.config.js`, `README.md`
**Learn:** `localhost` means "this computer", so another device can't use it. It needs your computer's own
address on the Wi-Fi, such as `192.168.1.5`. Addresses that start with `192.168.` work only inside one
Wi-Fi, so C2 and C3 can't open it from their buildings. That is why the school needs an online server.

## 2026-12-29: Lessons from zero

**What:** the `learn/` folder, with 10 lessons and a word list.

## 2026-12-29: Login limit fixed

**What:** after 10 login tries in a minute, the next ones must wait. This now covers `/admin/` too.
**Why:** a test on a real Linux server showed that 12 wrong passwords in a row were all accepted as tries.
Each Gunicorn worker counted alone, and the `/admin/` login had no limit.
**Files:** `admin_login` in `views.py`, `config/urls.py`, `deploy/coerr.service`, `tests.py`
**Learn:** workers do not share memory. Something can work on your computer and still fail on a server,
so test it in the real setup.

## 2026-12-29: Ready for an online server

**What:** scripts that prepare a rented server, update it, and back it up every night.
**Why:** C1, C2 and C3 are in different places and must share one system.
**Files:** the `deploy/` folder, `DEPLOY.md`, `backend/config/settings.py`, `backend/requirements.txt`

| New file in `deploy/` | Job |
|---|---|
| `setup.sh` | Prepares a new server. Run once |
| `update.sh` | Puts your newest code on the server |
| `build.sh` | Used by the two above: packages, tables, website, restart |
| `backup.sh` | Saves the database |
| `Caddyfile` | Settings of Caddy |
| `coerr.service` | Keeps Django running |
| `coerr-backup.timer` | Runs the backup every night |

**Learn:** `runserver` and `npm run dev` are only for building the system on your computer.
On a server, each part has its own job:

```
Browser  --https-->  Caddy  --/api/ and /admin/-->  Gunicorn (runs Django)  -->  MySQL
                       |
                       +--all other pages-->  the built Vue files in frontend/dist
```

## 2026-12-29: Comments and guide

**What:** a comment at the top of the main code files, and `GUIDE.md`.
**Why:** so you can change the system yourself.
**Learn:** a good comment says **why**, or gives a warning. The code already says **what** it does.

## 2026-12-29: Levels page

**What:** Students is one simple list. Levels is its own page, with a box for each level.
**Files:** `LevelsPage.vue` (new), `StudentsPage.vue`, `router.js`, `StaffLayout.vue`, `levels` in `views.py`
**Learn:** a new page needs three things: a file in `pages/`, a line in `router.js`, and a line in the menu.

## 2026-12-29: C1, C2 and C3 are separate

**What:** the building buttons at the top. Each page shows only the chosen building.
**Files:** `stores/school.js`, `StaffLayout.vue`, most pages, `building_from_query` in `views.py`
**Learn:** the chosen building is kept in one place, the **store**. When it changes, every page that
uses it changes too. `localStorage` makes each computer remember its choice.

## 2026-12-29: Teachers, classes, salaries and receipts

**What:** teachers with a fixed salary, classes, choosing a class, and the printed receipt.
**Files:** `models.py`, `serializers.py`, `views.py`, and the pages with the same names
**Learn:** salaries are hidden in **Django** (`IsBoss` and `TeacherSerializer`), not only in the menu.
Someone can always ask the server directly, so the server must be the one to say no.

## 2026-12-29: Made for the office

**What:** the online registration form was removed. Staff register students at the school.
**Files:** `RegisterPage.vue`, `FrontDeskPage.vue`, `StudentPage.vue`

## 2026-12-29: First version

**What:** intakes, registration, level test, and payments for new and old students.
**Learn:** a payment **copies** the fee instead of pointing to it. If the fee changes next year,
old receipts still show what the student really paid.
