# Putting the system on the school's online server

Follow the steps in order. You need about one hour, plus waiting time for the web address.

## 1. What to rent

| | Choose |
|---|---|
| Type | VPS (cloud server) |
| System | **Ubuntu 26.04 LTS**. Older versions do not have the MySQL version we need |
| Size | 2 GB memory or more, 40 GB disk |
| Place | Singapore, or the closest to the school |
| Web address | A domain name, for example `school.example.com` |

In this guide, change `SERVER_IP` to your server's number and `school.example.com` to your real address.

## 2. Connect the web address to the server

Where you bought the domain, open the DNS settings and add:

| Type | Name | Value |
|---|---|---|
| A | your address, for example `school` | `SERVER_IP` |

It can take from a few minutes to a few hours. This PowerShell command shows `SERVER_IP` when it is ready:

```powershell
nslookup school.example.com
```

**Wait for this before step 5.** The secure `https` address cannot be made without it.

## 3. Send the newest code to GitHub

On your computer:

```powershell
cd d:\COERR_Demo
git add .
git commit -m "Prepare for the school server"
git push
```

## 4. Let the server read the code

Your GitHub project is private, so the server needs its own key. Log in to the server from PowerShell:

```powershell
ssh root@SERVER_IP
```

If your server company gave you another username, use that instead of `root`. From here,
the commands run **on the server**:

```bash
sudo ssh-keygen -t ed25519 -f /root/.ssh/id_ed25519 -N ""
sudo cat /root/.ssh/id_ed25519.pub
```

Copy the line that starts with `ssh-ed25519`. On GitHub, open the project, then
**Settings > Deploy keys > Add deploy key**, and paste it. Leave **Allow write access** off.

Then download the code. The first time, it asks if you trust GitHub: type `yes`.

```bash
sudo apt-get update && sudo apt-get install -y git
sudo git clone git@github.com:Somethea19/COERR_SMS.git /srv/coerr
```

## 5. Set up everything

```bash
sudo bash /srv/coerr/deploy/setup.sh school.example.com
```

This takes a few minutes. It installs MySQL, Django, Gunicorn and Caddy, makes the empty database
with its own strong password, builds the website, starts the nightly backup, and closes everything
except the website and your own login.

If it stops with an error, fix the problem and run it again. It is safe to run more than once.

## 6. Make the boss account

```bash
cd /srv/coerr/backend
sudo .venv/bin/python manage.py createsuperuser
```

Open `https://school.example.com` and log in. Make the other staff accounts at
`https://school.example.com/admin/`:

- Office staff: tick "Staff status" only
- Boss and admin: tick "Staff status" and "Superuser status"

Use strong passwords. This website is on the internet, so anyone can try to log in.

## 7. Enter the school's information

1. **Setup**: the real fees for C1, C2 and C3. The levels are already there.
2. Bring in the students from Excel (this part is not built yet).
3. **Teachers**, **Intakes** and **Classes**.

Do not run `seed_demo` on the server.

---

## When you change the system later

Test the change on your computer, then send it with `git push`. On the server:

```bash
sudo bash /srv/coerr/deploy/update.sh
```

It makes a backup, gets the new code, updates the database tables and restarts the system.
Do it when the office is closed.

If you changed `deploy/Caddyfile` or `deploy/setup.sh`, run the command from step 5 again instead,
after `cd /srv/coerr && sudo git pull`.

## Backups

The server saves the database every night at 22:00 in `/var/backups/coerr`, and keeps 30 days.

**Copy a backup to another place every week.** If the server is lost, the backups on it are lost too.
First find the newest file name on the server:

```bash
sudo ls -lh /var/backups/coerr
```

Then, in PowerShell on your computer, with the real file name:

```powershell
scp root@SERVER_IP:/var/backups/coerr/coerr-2027-01-31-220000.sql.gz D:\
```

This file has students' private details. Keep it safe.

**To put a backup back.** This replaces everything now in the database:

```bash
sudo bash /srv/coerr/deploy/backup.sh
sudo systemctl stop coerr
sudo sh -c 'gunzip -c /var/backups/coerr/FILE_NAME.sql.gz | mysql coerr'
sudo systemctl start coerr
```

## When something goes wrong

| Problem | What to do on the server |
|---|---|
| The website does not open at all | `sudo systemctl status caddy` and check step 2 |
| The website opens but says "The server had a problem" | `sudo journalctl -u coerr -n 50` shows the last messages |
| "Too many tries" at login | Wait one minute. The limit is 10 tries a minute for each internet connection |
| Forgot a password | `cd /srv/coerr/backend`, then `sudo .venv/bin/python manage.py changepassword USERNAME` |
| Restart the system | `sudo systemctl restart coerr` |
| Check the nightly backup | `systemctl list-timers coerr-backup.timer` |

The settings are in `/srv/coerr/backend/.env`. After changing them, run `sudo systemctl restart coerr`.
Never send this file or its passwords to anyone.
