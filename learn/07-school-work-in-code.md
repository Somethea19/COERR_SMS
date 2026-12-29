# Lesson 7: The school's work in the code

Now we connect the real work of COERR to the code. We follow one new student, **Sreymom**.

## The steps of a student

The system calls each step a **stage**:

```
Register  -->  waiting_test  -->  waiting_payment  -->  enrolled
                (no level)       (level, not paid)       (paid)
```

The stage is **not saved** in the database. Django works it out from the other information:

From `backend/school/models.py`:

```python
    def stage(self):
        if self.level_id is None:
            return 'waiting_test'
        return 'enrolled' if hasattr(self, 'payment') else 'waiting_payment'
```

Why not save it? If we saved it, it could be wrong. For example, the stage could say "paid" with no payment.
When you work it out each time, it is always true.

## Step by step

### 1. Register

| | |
|---|---|
| Page | `RegisterPage.vue` |
| Request | `POST /api/register/` |
| Rules | `RegistrationSerializer` in `serializers.py` |
| New rows | One `Student` and one `Enrollment` (no level yet) |

The rules: registration must be open today, the phone and date of birth must be real,
and the same student can't register twice.

### 2. Test result

| | |
|---|---|
| Page | `TestResultsPage.vue` |
| Request | `PATCH /api/enrollments/12/` with `{"level": 3, "test_score": "60"}` |
| What changes | The `level` in the `Enrollment` |

She now has a level, so her stage is `waiting_payment`. She leaves the Test results list and appears in Payments.
Nobody "moved" her. Each page only asks for a different stage.

### 3. Payment

| | |
|---|---|
| Page | `PaymentsPage.vue` |
| Request | `POST /api/enrollments/12/pay/` with `{"total": "45.00"}` |
| Rules | `pay` in `views.py` |
| New row | One `Payment` |

Why does the page send the total? Imagine the boss changes the fee while the staff member has the old amount
on the screen. Django compares the two totals, and refuses if they are different.
The amount that is saved always comes from the `Fee` table.

The payment **copies** the amounts. If the fee changes next year, the old receipt does not.

### 4. Class

| | |
|---|---|
| Page | `StudentPage.vue` or `ClassPage.vue` |
| Request | `PATCH /api/enrollments/12/` with `{"school_class": 4}` |
| Rules | `check_class` in `serializers.py` |

The rules: she has paid, the class is for her building and level, and the class is not full.

### 5. Six months later

Sreymom comes back. She has already paid in an earlier intake, so she is an **old student**.
The function `returning_students` in `serializers.py` finds these students.
She does not take the test, and she pays the old student fee.

Her `Student` row stays the same. She gets a **new** `Enrollment`:

```
Student 12: Sreymom
   Enrollment 12: January, new, Pre1A, paid
   Enrollment 87: July,    old, 1A,    paid
```

## Doing two things or nothing: transaction

Registering makes two rows. What if the computer stops after the first one?
We would have a student with no enrollment. So we write this above the function:

```python
    @transaction.atomic
```

It means "do everything, or nothing". You will see it where one action changes several things.

`select_for_update()` is similar. It **locks** a row, so two staff members can't take the same payment
at the same moment. The second one waits, then sees "Already paid".

## Try it

Search for `Demo` on **Front desk** and choose a student who is waiting for the test result.
Take them through steps 2, 3 and 4 with `F12 > Network` open. Compare each request with the tables above.

## Check yourself

1. A student has a level but no payment. What is their stage?
2. How does the system know that a student is old?
3. Why does `Payment` copy the amount from `Fee`?

<details><summary>Answers</summary>

1. `waiting_payment`.
2. They paid in an earlier intake.
3. So old receipts stay correct when the fee changes.

</details>

Next: [Lesson 8: Login and security](08-login-and-security.md)
