# Lesson 8: Login and security

## How the system remembers you

Each request is separate. The server forgets you after every answer. So how do you stay logged in?

1. You send your username and password once.
2. Django checks them and makes a **session**: a note that says "this visitor is Thea".
3. Django gives your browser a **cookie**, a small ticket named `sessionid`.
4. The browser shows this ticket with every request, by itself.
5. **Log out** destroys the session, so the ticket does not work anymore.

It is like a wristband at an event: you show your ID card once, and after that only the wristband.

## Passwords are not saved

Django never saves your password. It saves a **hash**: the password mixed up in a way that can't be reversed.
At login, Django mixes what you typed in the same way and compares the results.

So nobody can read a forgotten password, not even the admin. You can only set a new one.

## Who can do what

| Person | Staff status | Superuser status | Can see |
|---|---|---|---|
| Not logged in | - | - | Only the login page |
| Office staff | Yes | No | Everything except salaries |
| Boss, admin | Yes | Yes | Everything |

The main rule is in `backend/config/settings.py`:

```python
    'DEFAULT_PERMISSION_CLASSES': ['rest_framework.permissions.IsAdminUser'],
```

It means: **every** address is for staff only, unless we say something different.
This is the safe way. If we forget to protect a new address, it is closed, not open.

For salaries there is a stronger rule, in `backend/school/views.py`:

```python
class IsBoss(BasePermission):
```

## The golden rule

**Never trust the browser. Always check in Django.**

We hide the **Salaries** menu from office staff, but hiding is not protecting. A person can write
`/api/salaries/` in the browser. They get 403, because Django checks too.

- Hiding a button in Vue makes the page **nice**.
- Checking in Django makes the system **safe**.

## Other protections in this project

| Danger | Protection |
|---|---|
| Guessing the password many times | After 10 tries in a minute, you must wait (429) |
| Another website sends a request with your cookie (called CSRF) | A secret `csrftoken` that only our page can read and send |
| Someone reads the data on the way | `https` on the online server. It mixes up everything that travels |
| Writing SQL in a search box to break the database (SQL injection) | Django always sends the text as text, never as a command |
| Passwords on GitHub | They are in `.env`, and Git ignores that file |

## Your part

The code can't protect against these. Only people can:

- Use a strong password, and never share an account.
- Never send `.env` or a backup file to anyone.
- When a staff member leaves, untick **Active** for their account in `/admin/`.

## Try it

1. Log in, press `F12`, then **Application > Cookies** (in Firefox: **Storage**). Find `sessionid` and `csrftoken`.
2. Open a private window (`Ctrl + Shift + N`) and go to `http://localhost:5173/api/teachers/`.
   You are not logged in there, so Django refuses.

## Check yourself

1. Why can't the admin tell you your old password?
2. We hide a button from office staff. Is the action now safe?
3. What is a cookie used for here?

<details><summary>Answers</summary>

1. Only the hash is saved, and it can't be reversed.
2. No. Django must check the permission too.
3. It is the ticket that shows Django who you are with each request.

</details>

Next: [Lesson 9: Git and the online server](09-git-and-server.md)
