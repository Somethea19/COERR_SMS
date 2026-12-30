# COERR English School

The office system: students, level tests, payments, classes, teachers and salaries. Students register at the school.
Django and MySQL in `backend/`, Vue in `frontend/`.

To see how the school works and what the system allows, read [BUSINESS_RULES.md](BUSINESS_RULES.md).
To change a feature or add something, read [GUIDE.md](GUIDE.md).
To put the system on the school's online server, read [DEPLOY.md](DEPLOY.md).
To put a test website on Vercel for friends and the team, read [VERCEL.md](VERCEL.md).
To work on the code with other people, read [TEAM.md](TEAM.md).
To see what changed and learn from it, read [CHANGES.md](CHANGES.md).

## First-time setup

Run these in PowerShell.

1. Create the database (it asks for your MySQL password):

       & "C:\Program Files\MySQL\MySQL Server 26.10\bin\mysql.exe" -u root -p -e "CREATE DATABASE coerr CHARACTER SET utf8mb4"

2. Open `backend\.env` and put your MySQL password after `DB_PASSWORD=`.
   On a new computer, copy `.env.example` to `.env` first, and install the packages:
   `python -m venv .venv`, then `.venv\Scripts\pip install -r requirements.txt`
   in `backend`, and `npm install` in `frontend`.

3. Create the tables and a staff account:

       cd backend
       .venv\Scripts\python manage.py migrate
       .venv\Scripts\python manage.py createsuperuser

4. Optional: add made-up students to try the system. Use this only in a test database.

       .venv\Scripts\python manage.py seed_demo

## Start it

Use two terminals.

    cd backend
    .venv\Scripts\python manage.py runserver

    cd frontend
    npm run dev

Open http://localhost:5173 and log in with your staff account.

## Let staff practise on their own device

For devices on the **same Wi-Fi** as your computer, and only with made-up students.
You do not need the two terminals above for this.

    cd d:\COERR_Demo
    powershell -ExecutionPolicy Bypass -File .\share-wifi.ps1

It shows an address such as `http://192.168.1.5:4173`. Staff open it in their browser and log in with
their own account. Keep the window open, and don't let the computer sleep. `Ctrl + C` stops sharing.

If it does not open on the other device:

- Is it on the same Wi-Fi? A guest Wi-Fi often does not let devices see each other.
- Did they write `http://` and the `:4173`?
- Did Windows ask about Node.js and the firewall? Choose **Allow**.
- Run the script again. The address can change on another day.

This is not for real work: the connection has no `https`, and it works only while your computer is on.
For real work, use the online server in [DEPLOY.md](DEPLOY.md).

## Let a friend in another place try it

This makes a temporary `https` link. It uses its own database, `coerr_demo`, with made-up students,
so your friend cannot change your normal data. Never put real students in it.

On a new computer, install the tunnel program once:

    winget install --id Cloudflare.cloudflared

Then, each time:

    cd d:\COERR_Demo
    powershell -ExecutionPolicy Bypass -File .\share-online.ps1

- The first time, it asks you to make a login for your friend. Use a new, strong password, not your own.
- Wait for the green link. Send the link and the password in separate messages.
- Keep the window open, and don't let the computer sleep. `Ctrl + C` stops sharing.
- The link is different every time. Anyone who has it can see the login page, so stop when your friend finishes.
- If it says the link does not work, Cloudflare has a problem or is slow. Try again later.

This is only for a short try. For real work, use the online server in [DEPLOY.md](DEPLOY.md).

## Each six-month intake

1. **Setup**: add levels, and the new and old student fee for each building.
2. **Intakes**: create the intake and its registration dates.
3. **Register**: enter each new student when they come to the school.
4. **Intakes**: set the test date and payment days.
5. **Test results**: give each new student a level.
6. **Payments**: take payment from old and new students, and print the receipt.
7. **Teachers** and **Classes**: add teachers, make the classes, and put paid students in them.
8. **Salaries** (boss and admin only): set each monthly salary in **Teachers**, then record it here every month.

Choose your building (C1, C2 or C3) at the top. Student lists, payments, classes and fees then
show only that building. Each computer remembers its choice, and any staff member can switch.

When any student comes in, search for them on **Front desk** to see their next step.

Add staff accounts and correct mistakes, such as a wrong payment or salary, at
http://127.0.0.1:8000/admin/. To find a payment there, search the student's name or phone.

- Office staff: tick "Staff status" only. They do not see salaries.
- Boss and admin: tick "Staff status" and "Superuser status". They see everything.

## Tests

    cd backend
    .venv\Scripts\python manage.py test
