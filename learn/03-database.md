# Lesson 3: The database

## A table is like an Excel sheet

| id | full_name | phone | is_active |
|---|---|---|---|
| 1 | Sok Dara | 012345678 | 1 |
| 2 | Chan Lina | 098765432 | 1 |

- A **table** is one sheet, for example all teachers.
- A **column** (field) is one kind of information.
- A **row** is one teacher.
- The **id** is a number MySQL gives to each row. It never changes, and no two rows have the same one.

Why not use Excel? In a database many people can work at the same time, wrong values can be refused,
and tables can be connected.

## Connecting tables

A student studies in C1. We don't write "C1" in every row. We write the **id** of the building:

```
school_building              school_enrollment
id | name                    id | student_id | building_id | level_id
 1 | C1          <-----------  7 |     12     |      1      |    3
 2 | C2
```

`building_id` is called a **foreign key**: a column that points to a row in another table.
If you rename C1, you change one row, and every student follows.

## The tables of this project

```
Student ----< Enrollment >---- Intake
                 |  |  |
                 |  |  +------ Building
                 |  +--------- Level
                 +------------ SchoolClass >---- Teacher ----< SalaryPayment
                 |
                 +------------ Payment (only one)

Fee >---- Building
```

`A ----< B` means one A has many B. For example, one teacher has many salary payments.

| Table | One row is |
|---|---|
| `Building` | C1, C2 or C3 |
| `Level` | One level, such as 1A |
| `Fee` | The price for one kind of student in one building |
| `Intake` | One six-month round |
| `Student` | One person |
| `Enrollment` | One student in one intake |
| `Payment` | One payment, with its receipt |
| `Teacher` | One teacher |
| `SchoolClass` | One class |
| `SalaryPayment` | One salary for one month |

### The most important idea: Enrollment

A student is one person for many years, but their level, building and payment change every six months.
So these are not in `Student`. They are in `Enrollment`:

```
Student: Sok Dara
   Enrollment: January intake, C1, Pre1A, paid $45
   Enrollment: July intake,    C1, 1A,    paid $40
```

This is how the system can show a student's history.

## Django writes the tables for you

You don't make tables by hand. You describe them in Python. This is called a **model**.

From `backend/school/models.py`:

```python
class Teacher(models.Model):
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20)
    date_of_birth = models.DateField(null=True, blank=True)
```

| Code | Meaning |
|---|---|
| `CharField` | Short text |
| `DateField` | A date |
| `DecimalField` | Money, always exact |
| `BooleanField` | Yes or no |
| `ForeignKey` | Points to another table |
| `null=True` | The database allows it to be empty |
| `blank=True` | Django's check allows it to be empty |

After you change a model, you run two commands:

| Command | What it does |
|---|---|
| `makemigrations` | Writes a file that describes the change, in `migrations/` |
| `migrate` | Makes the change in MySQL |

A **migration** is like a recipe for changing the tables. The online server follows the same recipes,
so its tables become the same as yours.

## Try it: look inside MySQL

These only **read** data, so you can't break anything.

```powershell
& "C:\Program Files\MySQL\MySQL Server 26.10\bin\mysql.exe" -u root -p coerr
```

Then write these, one at a time. Each one ends with `;`

```sql
SHOW TABLES;
SELECT * FROM school_building;
SELECT id, full_name, phone FROM school_student;
SELECT full_name FROM school_student WHERE full_name LIKE '%Dara%';
```

Django names each table `school_` + the model name, in small letters.

Now connect three tables, to see each student with their building:

```sql
SELECT s.full_name, b.name
FROM school_enrollment e
JOIN school_student s ON s.id = e.student_id
JOIN school_building b ON b.id = e.building_id;
```

`JOIN` means "follow the id into the other table". Write `exit` to leave.

**Be careful:** `SELECT` is safe. `UPDATE`, `DELETE` and `DROP` change or remove data, and there is no undo.

## Check yourself

1. Why is `level` in `Enrollment` and not in `Student`?
2. What is a foreign key?
3. You added a field in `models.py`, and the page says `Unknown column`. What did you forget?

<details><summary>Answers</summary>

1. The level changes every intake, and we want to keep the old ones.
2. A column that points to a row in another table, using its id.
3. `makemigrations` and `migrate`. Python knows the field, but MySQL does not have the column yet.

</details>

Next: [Lesson 4: The backend](04-backend-django.md)
