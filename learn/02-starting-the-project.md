# Lesson 2: Starting the project

## Three programs must run

| Program | How it starts |
|---|---|
| MySQL | By itself, when Windows starts |
| Django | You start it, in terminal 1 |
| Vue | You start it, in terminal 2 |

A **terminal** is a window where you write commands instead of clicking.

## Terminal 1: Django

```powershell
cd d:\COERR_Demo\backend
.venv\Scripts\python manage.py runserver
```

| Part | Meaning |
|---|---|
| `cd ...` | Go into this folder |
| `.venv\Scripts\python` | Use the Python that belongs to this project |
| `manage.py` | Django's tool. Many commands start with it |
| `runserver` | Start the backend on port 8000 |

## Terminal 2: Vue

```powershell
cd d:\COERR_Demo\frontend
npm run dev
```

| Part | Meaning |
|---|---|
| `npm` | The tool that installs and runs JavaScript programs |
| `run dev` | Run the command named `dev` in `package.json`. It starts **Vite** on port 5173 |

**Vite** shows your Vue pages and updates the browser at once when you save a file.

Both terminals must stay open. `Ctrl + C` stops a program.

## How 5173 reaches 8000

You open port 5173, but Django is on port 8000. This part of `frontend/vite.config.js` connects them:

```js
    proxy: { '/api': { target: 'http://127.0.0.1:8000', changeOrigin: false } },
```

It says: "if the address starts with `/api`, pass it to Django". (`127.0.0.1` is another way to write `localhost`.)

## The folders

```
COERR_Demo/
  backend/                 the server
    config/                settings for the whole backend
      settings.py          the main settings
      urls.py              the first list of addresses
    school/                our own code
      models.py            the tables
      serializers.py       the rules
      views.py             the answers
      urls.py              the addresses
      tests.py             automatic checks
      migrations/          history of the tables
    .env                   passwords (never share)
    .venv/                 Python packages (never edit)
    manage.py              Django's tool
    requirements.txt       list of the Python packages we use
  frontend/                the pages
    src/
      pages/               one file for each page
      components/          pieces used by many pages
      stores/              data shared by many pages
      router.js            which address opens which page
      api.js               talks to the backend
    node_modules/          JavaScript packages (never edit)
    package.json           list of the JavaScript packages we use
  deploy/                  files for the online server
  learn/                   these lessons
  share-wifi.ps1           lets devices on the same Wi-Fi practise
  share-online.ps1         lets a friend in another place practise
```

## What is a package?

A **package** is code that other people wrote and share for free. We use it so we don't build everything ourselves.
Django and Vue are packages too.

`requirements.txt` and `package.json` are shopping lists. `.venv` and `node_modules` are the bags of shopping.
Git keeps only the lists, because the bags are very big and can be filled again from the lists.

## What is `.env`?

Some values are different on each computer, or are secret, such as the MySQL password.
They are in `backend/.env`, and Django reads them when it starts. Git never saves this file.

So after you change `.env`, you must stop Django and start it again.

## Try it

1. Stop Django with `Ctrl + C`, but leave Vue running. Refresh the page and click around. What happens?
2. Start Django again and refresh. It works again.

This shows you that the pages (Vue) and the data (Django) are two different programs.

## Check yourself

1. Which commands start the two programs?
2. Why is `.venv` not on GitHub?
3. You changed the password in `.env` but Django still uses the old one. Why?

<details><summary>Answers</summary>

1. `.venv\Scripts\python manage.py runserver` in `backend`, and `npm run dev` in `frontend`.
2. It is very big, and anyone can make it again from `requirements.txt`.
3. Django reads `.env` only when it starts. Restart it.

</details>

Next: [Lesson 3: The database](03-database.md)
