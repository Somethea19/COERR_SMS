# Lesson 9: Git and the online server

## Git: a history of your code

**Git** saves pictures of your project over time. Each picture is a **commit**. You can look at an old one, or go back.

**GitHub** is a website that keeps a copy of your Git project online.

```
 your files  -- git add -->  chosen files  -- git commit -->  history on your computer  -- git push -->  GitHub
```

| Command | Meaning |
|---|---|
| `git status` | What did I change? Look at this first, always |
| `git diff` | Show the exact lines I changed |
| `git add .` | Choose all changes for the next commit |
| `git commit -m "Add teacher address"` | Save them, with a message |
| `git push` | Send my commits to GitHub |
| `git log --oneline` | Show the history |
| `git restore FILE` | Throw away my changes to this file (there is no undo) |

Good habits:

- Commit when something works. Small commits are better than one big one.
- Write a message that says what you did, not "update" or "fix".
- Git saves **code**, not the data in MySQL. For the data you need a backup.

## From your computer to the school

`localhost` works only for you. For all three buildings, the system must run on a **server**:
a computer that is always on and that everyone can reach.

| | On your computer | On the server |
|---|---|---|
| Who uses it | Only you | All staff |
| Runs Django | `runserver` | **Gunicorn**, which can serve many people |
| Shows the pages | Vite (`npm run dev`) | **Caddy**, which sends finished files |
| Address | `http://localhost:5173` | `https://` + the school's address |
| `DEBUG` | `1`: shows full errors, to help you | `0`: hides them, because they help attackers |
| Data | Demo students | Real students |

There is also a step in the middle, only for practice: `share-wifi.ps1` lets devices on **your Wi-Fi** open the
system. It uses an address such as `http://192.168.1.5:4173`. It stops when your computer is off, and it has no
`https`, so it is not for real students.

## Words about servers

| Word | Meaning |
|---|---|
| VPS | A server you rent in a big computer centre |
| Linux, Ubuntu | The system most servers use, like Windows on your computer |
| SSH | A safe way to write commands on a computer far away |
| IP address | The number of a computer on the internet |
| Domain | A name that is easy to remember, and points to an IP address |
| DNS | The phone book of the internet: it finds the IP address of a domain |
| Deploy | Put your system on the server |
| Build | Change the Vue files into small finished files the browser can use |

## How an update travels

```
 1. You change the code and test it on your computer
 2. git commit, then git push            --> GitHub has it
 3. On the server: deploy/update.sh      --> saves a backup, gets the code,
                                             runs migrate, builds, restarts
 4. All three buildings have the new version
```

The steps for the real server are in [DEPLOY.md](../DEPLOY.md). You don't need them until you rent one.

## Try it

These only read:

```powershell
cd d:\COERR_Demo
git status
git log --oneline
git show --stat
```

`git show --stat` shows which files the last commit changed.

## Check yourself

1. What is the difference between commit and push?
2. If your computer breaks, does GitHub have your students' data?
3. Why must `DEBUG` be `0` on the server?

<details><summary>Answers</summary>

1. Commit saves on your computer. Push sends it to GitHub.
2. No. GitHub has only the code. The data is in MySQL, so you need a backup of it.
3. With `1`, an error page shows parts of the code and settings to anyone.

</details>

Next: [Lesson 10: Practice](10-practice.md)
