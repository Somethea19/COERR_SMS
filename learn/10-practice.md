# Lesson 10: Practice

Now you do it. Start with exercise 1. Each one is a little harder.

## Make a safe place first

A **branch** is a separate copy of the code for trying things. Your real code, `main`, stays safe.
First make sure `git status` says there is nothing to commit. Then:

```powershell
cd d:\COERR_Demo
git switch -c practice
```

When you finish practising, throw away your changes and go back:

```powershell
git restore .
git switch main
```

`git restore .` deletes all changes you have not committed. That is what we want here, but only in practice.

If you make a new file, `git restore .` does not remove it. Delete it yourself.

---

## Exercise 1: Change words on a page

Change the title of the **Levels** page from `Levels in C1` to `All levels in C1`.

<details><summary>Help</summary>

The file is `frontend/src/pages/LevelsPage.vue`. Look for `<h1>`.

</details>
<details><summary>Answer</summary>

```html
      <h1>All levels in {{ school.building?.name }}, {{ school.intake.name }}</h1>
```

Leave the parts inside `{{ }}`. They are the data.

</details>

## Exercise 2: Change a colour

Make the green header blue.

<details><summary>Help</summary>

The file is `frontend/src/style.css`. Look for `--color-board`.

</details>
<details><summary>Answer</summary>

```css
  --color-board: #1d3f6e;
```

Everything that was green changes, because all pages use the same name.

</details>

## Exercise 3: Ask the database

Use `manage.py shell` (lesson 4) to find out:

1. How many levels are there?
2. How many students in C2 have not paid?

<details><summary>Help</summary>

A student who has not paid has no payment. In Django: `payment__isnull=True`.

</details>
<details><summary>Answer</summary>

```python
from school.models import *
Level.objects.count()
Enrollment.objects.filter(building__name='C2', payment__isnull=True).count()
```

</details>

## Exercise 4: Change a rule and break a test

In `serializers.py`, change `INTAKE_GAP_MONTHS = 6` to `3`. Then run the tests:

```powershell
cd d:\COERR_Demo\backend
.venv\Scripts\python manage.py test
```

What happens, and why?

<details><summary>Answer</summary>

The test `test_intakes_must_be_six_months_apart` fails. It tries to make an intake after 5 months
and expects Django to refuse. With your new rule, Django accepts it.

This is what tests are for: they tell you when a rule changes. If the school really changes the rule,
you change the test too. Now put `6` back and run the tests again.

</details>

## Exercise 5: Send something new from Django

Make `/api/info/` also say how many teachers there are.

<details><summary>Help</summary>

Find `class InfoView` in `views.py`. `Teacher` is already imported in that file.

</details>
<details><summary>Answer</summary>

```python
        return Response({'current_intake': current and current.pk, 'currency': settings.CURRENCY,
                         'teacher_count': Teacher.objects.count()})
```

Log in, then open `http://localhost:5173/api/info/` to see the JSON.

</details>

## Exercise 6: Make a new page

Follow [Example 3 in GUIDE.md](../GUIDE.md#7-example-3-add-a-new-page) to add a Help page.
Then show the number of teachers on it.

<details><summary>Help</summary>

The store already has the list: `school.teachers`. A list has `.length`.

</details>
<details><summary>Answer</summary>

Give the template one parent `<div>`, because now there are two things in it:

```html
<template>
  <div>
    <h1>Help for {{ school.building?.name }}</h1>
    <p>Teachers: {{ school.teachers.length }}</p>
  </div>
</template>
```

When you go back to `main`, delete `frontend/src/pages/HelpPage.vue`.

</details>

## Exercise 7: Explain it

Close all the files. On paper, draw what happens when staff click **Confirm payment**,
from the click to the receipt. Use lesson 6 as the model. Then compare with lesson 7, step 3.

If you can explain it to a friend, you understand it.

---

## When you are ready for real work

Go back to `main`, and do [Example 1 in GUIDE.md](../GUIDE.md#5-example-1-add-an-address-to-teachers).
It changes the database too, so it uses everything from these lessons.

Don't do Example 1 on the `practice` branch: MySQL keeps the new column even when you go back to `main`.
