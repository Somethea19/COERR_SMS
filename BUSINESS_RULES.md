# Business rules of the COERR school system

This document says **how the school works and what the system allows**. It is for the boss, the office staff and
the people who write the code. It describes the system as it is on 30 December 2026.

Each rule has a number, so you can say "rule P3" when you talk about it. In the tables, **How** means:

- **Blocked**: the system refuses anything that breaks the rule.
- **Automatic**: the system does it by itself.
- **Warning**: the system shows a message, but staff can continue.
- **Office**: people follow the rule. The system does not check it.

## 1. Words

| Word | Meaning |
|---|---|
| Building | C1, C2 or C3. They are in different places and share one system |
| Intake | One round of six months: registration, level test, payment, classes |
| Level | What the student studies: Pre0, Pre1A, 1A, 1B ... 7A, 7B, 8 ... 12 |
| New student | Registers, takes the level test, and pays the new student fee |
| Old student | Paid in an earlier intake, and comes back |
| Enrolled | Has a level and has paid in this intake |
| Office staff | Normal accounts |
| Boss and admin | Accounts that can also see salaries and correct mistakes in `/admin/` |

## 2. The way of a student

```
New student:  Register  ->  Level test  ->  Pay new fee  ->  Choose class
Old student:                                Pay old fee  ->  Choose class
```

| Status | When |
|---|---|
| Waiting for test result | Registered, no level yet |
| Waiting for payment | Has a level, not paid yet |
| Enrolled | Paid |

## 3. Users and access

| No. | Rule | How |
|---|---|---|
| U1 | Only staff can use the system. Students, parents and teachers have no login | Blocked |
| U2 | Only the boss and admin can see and record salaries | Blocked |
| U3 | Any staff member can work with any building | Automatic |
| U4 | Each computer remembers its last building | Automatic |
| U5 | After 10 login tries in one minute, the next ones must wait | Blocked |
| U6 | Only an admin can correct a payment or a salary, in `/admin/` | Blocked |

## 4. Intakes and dates

| No. | Rule | How |
|---|---|---|
| I1 | A new intake opens at least 6 calendar months from every other intake. For example, 5 January and 2 July is allowed | Blocked |
| I2 | All buildings use the same dates | Automatic |
| I3 | Registration closes on or after the day it opens | Blocked |
| I4 | The level test is on or after the day registration closes | Blocked |
| I5 | The new student payment day needs a test date, and is on or after it | Blocked |
| I6 | The test date and payment days can be set later | Automatic |
| I7 | The test and payment days are information for staff. A result or payment on another day is still accepted | Office |

## 5. Registering a new student

| No. | Rule | How |
|---|---|---|
| R1 | Students register at the school. Staff enter their details | Office |
| R2 | Registration works only between the opening and closing dates | Blocked |
| R3 | Name, date of birth, phone and building are needed. Gender is optional | Blocked |
| R4 | The date of birth is before today, and not before 1900 | Blocked |
| R5 | The phone has 8 to 15 digits. Spaces and dashes are removed | Blocked |
| R6 | A person with the same name, date of birth **and** phone cannot register again in the same intake, or after they have paid in any intake | Blocked |
| R7 | A person who registered before but never paid can register again as a new student. They keep their student number | Automatic |
| R8 | Every student gets one number for all intakes, for example `C00012` | Automatic |
| R9 | A student has one place in each intake: one building, one level, one class | Blocked |

## 6. Levels

| No. | Rule | How |
|---|---|---|
| L1 | A new student gets a level after the test. The score is optional | Office |
| L2 | An old student does not take the test. The system suggests their last level, and staff can change it | Automatic |
| L3 | All buildings use the same list of levels | Automatic |
| L4 | A level can change after payment. The student pays nothing more and leaves their class | Automatic |
| L5 | A student who has paid must keep a level | Blocked |

## 7. Fees and payments

| No. | Rule | How |
|---|---|---|
| P1 | The fee depends on the **building** and on **new or old** student. It does not depend on the level | Automatic |
| P2 | Total = school fee + book | Automatic |
| P3 | A student needs a level before they pay | Blocked |
| P4 | A student pays once in each intake, the whole amount | Blocked |
| P5 | Staff cannot type another amount. It always comes from **Setup** | Blocked |
| P6 | If the fee of that building is not set, payment is not possible | Blocked |
| P7 | If the fee changed while staff had the page open, they must load the page again and check it | Blocked |
| P8 | A new fee is for later payments only. Old receipts never change | Automatic |
| P9 | An old student is a person who paid in **any** earlier intake, even if they missed some | Automatic |
| P10 | An old student joins the intake when they come to pay. They do not register | Automatic |
| P11 | The building cannot change after payment | Blocked |
| P12 | Each payment has a receipt number, for example `R000012`, and saves the date and who received the money | Automatic |
| P13 | The receipt shows the student's building at the top, for example `COERR ( C1 )` | Automatic |

If a payment is wrong, an admin corrects it in `/admin/`. If the building was wrong, the admin deletes the
payment, staff change the building, and the student pays again.

## 8. Classes

| No. | Rule | How |
|---|---|---|
| CL1 | A class has one intake, one building, one level and one time | Automatic |
| CL2 | Monday to Friday: lessons of 1 hour. They start every hour from 11:00, and the last one ends at 20:00 | Blocked |
| CL3 | Saturday and Sunday: lessons of 2 hours 30 minutes, at 12:30 and 15:00 | Blocked |
| CL4 | A teacher cannot teach two classes at the same time, also not in two buildings | Blocked |
| CL5 | A room cannot be used by two classes at the same time in one building | Blocked |
| CL6 | Two classes of the same level at the same time in one building are unusual | Warning |
| CL7 | The teacher, room and student limit are optional | Automatic |
| CL8 | The office chooses the class of each student | Office |
| CL9 | A student must pay before they join a class | Blocked |
| CL10 | The class must have the student's intake, building and level | Blocked |
| CL11 | A full class takes no more students. The limit cannot be less than the students already in it | Blocked |
| CL12 | A class with students cannot be deleted, and its intake, building and level cannot change | Blocked |
| CL13 | When a student's level or building changes, they leave their class | Automatic |

## 9. Teachers and salaries

| No. | Rule | How |
|---|---|---|
| T1 | A teacher can work in more than one building | Automatic |
| T2 | A teacher who leaves is marked as left, not deleted. The website does not offer them for new classes | Automatic |
| T3 | Each teacher has a fixed monthly salary | Office |
| T4 | A teacher is paid once for each month | Blocked |
| T5 | The system suggests the monthly salary, but the boss can record another amount with a note | Automatic |
| T6 | A recorded salary cannot be changed on the website. An admin corrects it in `/admin/` | Blocked |

## 10. Lists in Setup

| No. | Rule | How |
|---|---|---|
| S1 | Building, level and intake names are used only once | Blocked |
| S2 | Something in use cannot be deleted. For example, a level that has students | Blocked |
| S3 | All staff can change fees, levels, intakes and teachers | Automatic |

## 11. Not decided yet

The system does not have these parts, or the school has not confirmed the rule.

**Parts the school will explain later**

- Attendance
- Exams, and moving up a level
- More teacher details

**Questions for the boss**

1. Can a student pay in parts, get a discount or get money back? Now the system does not allow it (P4, P5).
2. Should only the boss change the fees? Now all staff can (S3).
3. If someone has the same name and birthday but another phone, should staff see a warning? Now the system makes a second student (R6).
4. Is a student who comes back after some years still an "old student"? Now they are (P9).
5. Should payment before the payment day be refused? Now it is accepted (I7).

**Before real use**

The students who are in Excel now must be put in the system. If not, it sees them as new students, and they pay the
new student fee (P9).

## 12. For the people who write the code

Every **Blocked** rule is checked by Django, not only by the website.

| Rules | Where |
|---|---|
| U1, U2 | `DEFAULT_PERMISSION_CLASSES` in `backend/config/settings.py`, and `IsBoss` in `views.py` |
| U5 | `DEFAULT_THROTTLE_RATES` in `backend/config/settings.py` |
| I1 to I5 | `IntakeSerializer` and `INTAKE_GAP_MONTHS` in `serializers.py` |
| R2 to R7 | `RegistrationSerializer` and `PersonRules` in `serializers.py` |
| R9 | `Enrollment` in `models.py` |
| L4, L5, P11, CL9 to CL11, CL13 | `EnrollmentSerializer` in `serializers.py` |
| P1 to P7 | `pay` in `views.py` |
| P9, P10 | `returning_students` and `ReturningEnrollmentSerializer` in `serializers.py` |
| CL2, CL3 | `STARTS` and `LENGTH` in `models.py`, and `starts` in `ClassForm.vue` |
| CL6 | `sameLevel` in `ClassForm.vue` |
| CL4, CL5, CL11, CL12 | `SchoolClassSerializer` in `serializers.py` |
| T4 | `SalarySerializer` in `serializers.py` |
| S2 | `SetupViewSet` in `views.py` |

`models.py`, `serializers.py` and `views.py` are in `backend/school/`.

**When a rule changes:** change the code, change its test in `backend/school/tests.py`, and change this document in
the same commit.
