# Guide: how to change this system

Use this guide when you want to change a feature or add something new.
To install or start the system, see [README.md](README.md). To see what changed before, see [CHANGES.md](CHANGES.md).
To put it on the online server, see [DEPLOY.md](DEPLOY.md).

**Contents**

1. [How the system works](#1-how-the-system-works)
2. [Before you change anything](#2-before-you-change-anything)
3. [Which file do I open?](#3-which-file-do-i-open)
4. [Small changes](#4-small-changes)
5. [Example 1: add an address to teachers](#5-example-1-add-an-address-to-teachers)
6. [Example 2: add an address to students](#6-example-2-add-an-address-to-students)
7. [Example 3: add a new page](#7-example-3-add-a-new-page)
8. [After you change something](#8-after-you-change-something)
9. [When something goes wrong](#9-when-something-goes-wrong)
10. [Things to be careful with](#10-things-to-be-careful-with)

## 1. How the system works

The system has three parts:

| Part | Folder | Job |
|---|---|---|
| Vue | `frontend/` | The pages staff see and click |
| Django | `backend/` | Checks the school's rules, then saves or reads data |
| MySQL | (not in this folder) | Keeps the data |

When staff click **Save teacher**, this happens:

```
TeachersPage.vue  ->  api.js  ->  urls.py  ->  views.py  ->  serializers.py  ->  models.py  ->  MySQL
   the form         sends it    finds the     answers it     checks the        the table
                                   view                         rules
```

So when you add a new detail, you usually change **models.py**, then **serializers.py**, then a **page**.

### Words used in the code

| Word | Meaning |
|---|---|
| Intake | One six-month round, with its registration, test and payment dates |
| Enrollment | One student in one intake: their building, level, class and payment |
| Kind | `new` or `old` student |
| Stage | The student's step: `waiting_test`, `waiting_payment` or `enrolled` |
| Boss | An account with "Superuser status". Only the boss and admin see salaries |

## 2. Before you change anything

**Save a copy of the data.** Run this in PowerShell. It asks for your MySQL password.

```powershell
& "C:\Program Files\MySQL\MySQL Server 26.10\bin\mysqldump.exe" -u root -p --set-gtid-purged=OFF --result-file="D:\coerr_backup.sql" coerr
```

**Save the code in Git**, so you can go back if a change goes wrong:

```powershell
cd d:\COERR_Demo
git add .
git commit -m "Before adding teacher address"
```

This saves on your computer only. `git push` also sends it to GitHub.
Git does not save `.env` or `.sql` files, because they are private.

The data copy has students' private details. Keep it somewhere safe, and do not send it to anyone.

## 3. Which file do I open?

### Pages (in `frontend/src/pages/`)

| Page in the menu | File |
|---|---|
| Front desk | `FrontDeskPage.vue` |
| Register | `RegisterPage.vue` (the boxes are in `components/StudentFields.vue`) |
| Test results | `TestResultsPage.vue` |
| Payments | `PaymentsPage.vue` |
| Printed receipt | `ReceiptPage.vue` |
| Students | `StudentsPage.vue` |
| One student | `StudentPage.vue` |
| Levels | `LevelsPage.vue` |
| Classes | `ClassesPage.vue` (the form is in `components/ClassForm.vue`) |
| One class | `ClassPage.vue` |
| Teachers | `TeachersPage.vue` |
| Salaries | `SalariesPage.vue` |
| Intakes | `IntakesPage.vue` |
| Setup | `SetupPage.vue` |
| Login | `LoginPage.vue` |

### Other files

| I want to change... | File |
|---|---|
| The menu, header or building buttons | `frontend/src/components/StaffLayout.vue` |
| Colours | `frontend/src/style.css` |
| How dates, times and money look | `frontend/src/format.js` |
| The tables in the database | `backend/school/models.py` |
| The school's rules and error messages | `backend/school/serializers.py` |
| What the server answers, and taking payments | `backend/school/views.py` |
| Password, money and time zone | `backend/.env` |
| Login limit (tries a minute) | `DEFAULT_THROTTLE_RATES` in `backend/config/settings.py` |
| The online server | the `deploy/` folder |
| The test website on Vercel | `vercel.json`, `backend/config/vercel.py`, `backend/vercel_build.py` and `backend/requirements-vercel.txt` |
| Practice on other devices in the same Wi-Fi | `share-wifi.ps1`, and `preview` in `frontend/vite.config.js` |
| Practice for a friend in another place | `share-online.ps1`, and `preview` in `frontend/vite.config.js` |

Every file starts with a comment that says what it does.

## 4. Small changes

First check if you can do it **on the website**, without code:

| Change | Where |
|---|---|
| Fees | Setup |
| Building names | Setup |
| Add, rename or remove a level | Setup |
| Registration, test and payment dates | Intakes |
| Staff accounts, or a wrong payment | http://127.0.0.1:8000/admin/ |

These need a small change in the code:

| Change | File | Look for |
|---|---|---|
| Words on a page | The page's file | The words you see on the screen |
| Order of the menu | `StaffLayout.vue` | `const links` |
| Green or yellow colour | `style.css` | `--color-board` or `--color-chalk` |
| Top of the receipt | `ReceiptPage.vue` | `COERR (` |
| Lines on the receipt | `ReceiptPage.vue` | `const lines` |
| Months between intakes | `serializers.py` | `INTAKE_GAP_MONTHS` |
| Length of a lesson | `models.py` | `LENGTH` |
| Start times of classes | `models.py` **and** `ClassForm.vue` | `STARTS` and `const starts` |
| Money (for example riel) | `backend/.env` | `CURRENCY=USD`, change to `CURRENCY=KHR` |
| Students shown on one page of a list | `backend/config/settings.py` | `PAGE_SIZE` |

After changing `.env`, stop Django with `Ctrl + C` and start it again.
Changing `CURRENCY` changes only the money sign. It does not convert the amounts.

## 5. Example 1: add an address to teachers

Do the same steps for any other teacher detail.

**Step 1. Add the column.** In `backend/school/models.py`, find `class Teacher` and add a line under `phone`:

```python
    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=200, blank=True)
```

`blank=True` means staff can leave it empty. Keep it, because the teachers you already have don't have an address yet.

**Step 2. Update the database.** In PowerShell:

```powershell
cd d:\COERR_Demo\backend
.venv\Scripts\python manage.py makemigrations
.venv\Scripts\python manage.py migrate
```

**Step 3. Let the website see it.** In `backend/school/serializers.py`, find `class TeacherSerializer` and add `'address'` to `fields`:

```python
        fields = ['id', 'full_name', 'phone', 'address', 'date_of_birth', 'is_active', 'monthly_salary']
```

**Step 4. Add it to the form.** In `frontend/src/pages/TeachersPage.vue`, find `function edit(teacher)`.
Add `address` to both lines:

```js
    ? { id: teacher.id, full_name: teacher.full_name, phone: teacher.phone, address: teacher.address, date_of_birth: teacher.date_of_birth ?? '', is_active: teacher.is_active }
    : { full_name: '', phone: '', address: '', date_of_birth: '', is_active: true }
```

Then add a box under the "Phone number" box:

```html
      <FormField label="Address" :error="fields.address"><input v-model="form.address" class="field" maxlength="200" /></FormField>
```

**Step 5. Test it.** Follow [part 8](#8-after-you-change-something).

### Kinds of columns

| Detail | Write this in `models.py` | Box in the page |
|---|---|---|
| Short text | `models.CharField(max_length=200, blank=True)` | `<input class="field" />` |
| Date | `models.DateField(null=True, blank=True)` | `<input type="date" class="field" />` |
| Whole number | `models.PositiveIntegerField(null=True, blank=True)` | `<input type="number" class="field" />` |
| Yes or no | `models.BooleanField(default=False)` | `<input type="checkbox" />` |

An empty date or number must be sent as `null`, not as empty text. In `TeachersPage.vue`,
see how `save()` does this for `date_of_birth`.

## 6. Example 2: add an address to students

**Step 1.** In `models.py`, find `class Student(` and add this under `phone`:

```python
    address = models.CharField(max_length=200, blank=True)
```

**Step 2.** Run `makemigrations` and `migrate`, as in Example 1.

**Step 3.** In `serializers.py`, change **two** places:

```python
# In class StudentSerializer, add 'address' to fields:
        fields = ['id', 'code', 'full_name', 'gender', 'date_of_birth', 'phone', 'address']

# In class RegistrationSerializer, add a line under phone:
    address = serializers.CharField(max_length=200, required=False, allow_blank=True)
```

**Step 4.** In `frontend/src/components/StudentFields.vue`, add a box before `</template>`:

```html
  <FormField label="Address" :error="errors.address">
    <input v-model="form.address" class="field" maxlength="200" />
  </FormField>
```

**Step 5.** In `frontend/src/pages/RegisterPage.vue`, add `address: ''` to `blank`:

```js
const blank = () => ({ full_name: '', gender: '', date_of_birth: '', phone: '', address: '' })
```

In the same file, "Register again" copies the student's saved details. Add `address` to both lines there too:

```js
    const { full_name, gender, date_of_birth, phone, address } = await api(`students/${route.query.student}`, { query: { intake: school.intakeId } })
    form.value = { full_name, gender, date_of_birth, phone, address }
```

**Step 6.** In `frontend/src/pages/StudentPage.vue`, find `function edit()` and add `address` to both lines:

```js
  const { full_name, gender, date_of_birth, phone, address } = student.value
  form.value = { full_name, gender, date_of_birth, phone, address }
```

To show it on the student's page, add a line under "Phone":

```html
            <div class="flex"><dt class="w-36 text-quiet">Address</dt><dd>{{ student.address || 'Not written' }}</dd></div>
```

## 7. Example 3: add a new page

**Step 1.** Make a file `frontend/src/pages/HelpPage.vue`:

```html
<script setup>
import { useSchool } from '../stores/school'

const school = useSchool()
</script>

<template>
  <h1>Help for {{ school.building?.name }}</h1>
</template>
```

**Step 2.** In `frontend/src/router.js`, import it at the top, then add it inside `children`:

```js
import HelpPage from './pages/HelpPage.vue'
```
```js
        { path: 'help', name: 'help', component: HelpPage },
```

**Step 3.** In `frontend/src/components/StaffLayout.vue`, add it to `links`:

```js
  ['help', 'Help'],
```

If the page needs a new table (for example attendance), you also need:

1. a class in `models.py`, then `makemigrations` and `migrate`
2. a serializer in `serializers.py`
3. a view in `views.py`
4. a line in `urls.py`
5. a line in `admin.py`

`Teacher` is the easiest one to copy. Search for the word `Teacher` in each file to see how it is done.

## 8. After you change something

1. Run the tests. The last lines must say `OK`:

   ```powershell
   cd d:\COERR_Demo\backend
   .venv\Scripts\python manage.py test
   ```

   The tests use their own empty database. They do not touch your real data.

2. Check that the website builds. It must say `built`:

   ```powershell
   cd d:\COERR_Demo\frontend
   npm run build
   ```

3. Open the page and try the change yourself. Try a wrong value too.

4. Write what you changed at the top of `CHANGES.md`: what, why and which files. It helps you remember.

5. When it works, save it: `git add .` then `git commit -m "Add teacher address"`.

If you changed a rule on purpose, its test will fail. Change the test in `backend/school/tests.py` to the new rule.
Then change the rule in [BUSINESS_RULES.md](BUSINESS_RULES.md) too.

## 9. When something goes wrong

| What you see | What to do |
|---|---|
| `Unknown column ...` or `Table ... doesn't exist` | Run `makemigrations`, then `migrate` |
| `Access denied for user` | Check `DB_PASSWORD` in `backend/.env` |
| `Can't connect to MySQL server` | Start the MySQL service (`MySQL2610`) in Windows Services |
| "Cannot reach the server" or "The server had a problem" on the website | Look at the Django terminal. Is it running? The last lines show the error |
| The page is empty or white | Press `F12` in the browser and open **Console** to read the error |
| A new detail does not save | Did you add its name to `fields` in `serializers.py`? |
| `Port 5173 is already in use` | The website is already running in another terminal |
| `makemigrations` asks for a default value | Choose 2 to stop, then add `blank=True` (text) or `null=True, blank=True` (date, number) |

To undo changes to a file that you have not committed yet (**the changes are lost**):

```powershell
git restore frontend/src/pages/TeachersPage.vue
```

To put back the data from your copy, first stop Django. **This replaces everything now in the database.**

```powershell
& "C:\Program Files\MySQL\MySQL Server 26.10\bin\mysql.exe" -u root -p --commands coerr -e "source D:/coerr_backup.sql"
```

## 10. Things to be careful with

- **Don't edit or delete files in `backend/school/migrations/`.** They are the history of your database.
- **Don't delete a column that has data** until you have a backup. `migrate` deletes the data in it too.
- **Don't share `backend/.env`.** It has your MySQL password.
- **Don't run `seed_demo` in the real database.** It adds made-up students.
- **Put every rule in Django.** Hiding a button on the website is not enough to protect something, such as salaries.
- **Change one thing at a time**, then test. It is much easier to find a mistake.
