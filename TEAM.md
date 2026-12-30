# Working on this project as a team

Everyone has their own copy of the code and their own practice database. GitHub joins the code together.
Git shares **code only**. Students and payments in one person's MySQL are not shared.

## 1. Invite people (project owner, once)

The project on GitHub is public. Anyone can read and clone it, but only invited people can push changes to it.
To invite someone, open it on GitHub, then **Settings > Collaborators > Add people**, and add their GitHub
username. They must accept the invitation. They can change the code, so add only your team.

## 2. Set up your computer (each new person, once)

Install Git, Python, Node.js and MySQL. Then, in PowerShell:

    git clone https://github.com/Somethea19/COERR_SMS.git
    cd COERR_SMS\backend
    python -m venv .venv
    .venv\Scripts\pip install -r requirements.txt
    copy .env.example .env
    cd ..\frontend
    npm ci

Open `backend\.env`. Put your **own** MySQL password after `DB_PASSWORD=`, and long random text after
`SECRET_KEY=`. Then follow "First-time setup" in [README.md](README.md): step 1 (database), step 3 (tables and
login) and step 4 (made-up students). After that, "Start it" shows how to open the system.

## 3. Every time you change something

**Start** from the newest code, on your own branch. Use a short name that says what you do:

    git switch main
    git pull
    git switch -c add-teacher-address

**Change** the code and try it. Then run the tests:

    cd backend
    .venv\Scripts\python manage.py test
    cd ..

**Send** it to GitHub:

    git status
    git add .
    git commit -m "Add teacher address"
    git push -u origin add-teacher-address

**Ask for a check.** Open the project on GitHub and choose **Compare & pull request**. Another person reads it,
then chooses **Merge pull request** (with **Create a merge commit**, see [VERCEL.md](VERCEL.md)). Now it is in `main`, and everyone gets it with `git pull`.

## 4. After you pull other people's changes

If they changed packages or tables, your copy needs them too. It is safe to run these every time:

    cd backend
    .venv\Scripts\pip install -r requirements.txt
    .venv\Scripts\python manage.py migrate
    cd ..\frontend
    npm ci

## 5. Team rules

- Do not work directly on `main`. Use a branch and a pull request.
- Tell the others what you are working on, so two people don't change the same file.
- Pull often, and keep each change small.
- Only one person at a time changes `backend/school/models.py`. Commit the new file in `migrations/` with it.
- Never put `.env`, passwords or real student data on GitHub. The project is public, so everyone could see them.
- Ask the team before you add a new package.

## 6. If Git says "conflict"

Two people changed the same lines. Git marks the place in the file:

    <<<<<<< HEAD
    your lines
    =======
    their lines
    >>>>>>> main

Keep the correct lines, delete the three marker lines, and run the tests. Then `git add .` and `git commit`.
If you are not sure, stop and ask the person who wrote the other lines. `git merge --abort` cancels the merge.
