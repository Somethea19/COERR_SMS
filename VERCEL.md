# Putting the test website on Vercel

This is for **testing with friends and the team**, with made-up students only. For the real school, use
[DEPLOY.md](DEPLOY.md).

```
browser -> Vercel -> pages (frontend/)
                  -> /api/ and /admin/ (backend/) -> TiDB Cloud (database)
```

Vercel has no MySQL, so the database is at **TiDB Cloud**, which works like MySQL. Your own computer still
uses its normal MySQL.

## 1. Make the database

1. Make an account at https://tidbcloud.com.
2. Create a free **Starter** instance. For the region, choose **Singapore**, because `vercel.json` runs Django there.
3. Open **Connect**, and make a password. Keep the page open. You need the host, user and password in step 2.

You do not need to create tables. The first deploy does that.

## 2. Make the website

1. Log in at https://vercel.com with the **GitHub account that owns the project**. Choose the free Hobby plan.
2. Choose **Add New > Project** and import `COERR_SMS`.
3. Look at **Root Directory**. It must be the top folder (empty, or `./`). If Vercel chose `backend` or `frontend`,
   change it. `vercel.json` is in the top folder and has the other settings.
4. Before you press Deploy, add these **Environment Variables**:

| Name | Value |
|---|---|
| `SECRET_KEY` | Long random text. The command below makes one |
| `DB_HOST` | The host from TiDB Cloud |
| `DB_PORT` | `4000` |
| `DB_USER` | The whole user from TiDB Cloud, with the part before the dot |
| `DB_PASSWORD` | The password from TiDB Cloud |
| `DB_NAME` | `coerr` |
| `ADMIN_USERNAME` | The name of the first login |
| `ADMIN_PASSWORD` | A new, strong password for it |

To make a `SECRET_KEY`, run this in PowerShell, in the `backend` folder:

    .venv\Scripts\python -c "import secrets; print(secrets.token_urlsafe(50))"

Do not add `DEBUG`. Without it, strangers cannot see full errors.

5. Press **Deploy**. The first deploy makes the tables, the first login and the made-up students.
6. Open the link and log in. After that, you can delete `ADMIN_USERNAME` and `ADMIN_PASSWORD` from Vercel.

Make a login for each friend at the link + `/admin/`. Tick only **Staff status**, so they cannot see salaries.

## 3. Changing the website

Every time `main` changes on GitHub, Vercel puts the new version online by itself. New tables are added too.

**On the free plan, only commits made by the owner of the Vercel account go online.** When a teammate has a
change, the owner opens the pull request and chooses **Create a merge commit**. Do not choose "Squash and
merge" or "Rebase and merge", because then the last commit can belong to the teammate and Vercel stops it.

A branch that is not in `main` can get its own **preview** link. A preview uses the same database, but does not
change its tables. So a branch with new tables works only after it is in `main`.

If you change a version in `requirements.txt`, change it in `requirements-vercel.txt` too.

## 4. If something goes wrong

Open the project on Vercel, then **Deployments**, then the newest one, and read the red lines.

| Message | What to do |
|---|---|
| `Failed to build mysqlclient` | **Root Directory** is wrong. In **Settings > Build and Deployment**, make it empty and save. Then deploy again |
| `SECRET_KEY is missing` | Add it in **Settings > Environment Variables**, then deploy again |
| `Add ADMIN_USERNAME and ADMIN_PASSWORD` | Add both, then deploy again |
| `Access denied` | Check `DB_USER` (with the part before the dot) and `DB_PASSWORD` |
| `Can't connect to MySQL server` | Check `DB_HOST` and `DB_PORT` |
| `This password is too short` or `too common` | Choose a stronger `ADMIN_PASSWORD` |

Changed variables work only after a new deploy.
