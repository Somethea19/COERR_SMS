# Lesson 4: The backend (Django)

The backend waits for requests and answers them. A request passes through four files:

```
request --> urls.py --> views.py --> serializers.py --> models.py --> MySQL
            "who        "what to     "is it correct?"   "the table"
           answers?"      do"
```

We will follow **teachers** through all four.

## 1. urls.py: who answers?

From `backend/school/urls.py`:

```python
router.register('teachers', views.TeacherViewSet)
```

"If the address is `/api/teachers/`, `TeacherViewSet` answers." This one line makes several addresses:

| Request | Meaning |
|---|---|
| `GET /api/teachers/` | The list |
| `POST /api/teachers/` | Add one |
| `GET /api/teachers/5/` | Read teacher number 5 |
| `PATCH /api/teachers/5/` | Change teacher number 5 |
| `DELETE /api/teachers/5/` | Remove teacher number 5 |

## 2. views.py: what to do

From `backend/school/views.py`:

```python
class TeacherViewSet(SetupViewSet):
    queryset = Teacher.objects.all()
    serializer_class = TeacherSerializer
```

It is short because **Django REST Framework** already knows how to list, add, change and delete.
We only tell it which rows (`queryset`) and which serializer.

`class A(B)` means "A has everything B has". `SetupViewSet` has a special answer for deleting something in use,
so teachers get that too.

Some work is special, so we write it ourselves. Taking a payment is one example:
find `def pay(` in `views.py`. You can read it from top to bottom like a story:

1. Get the enrollment.
2. No level yet? Stop.
3. Already paid? Stop.
4. Find the fee. No fee? Stop.
5. Is the total the same as on the screen? If not, stop.
6. Save the payment.

## 3. serializers.py: is it correct?

A serializer does two jobs:

- **Out:** turns a row into JSON.
- **In:** checks what staff typed, before it is saved.

From `backend/school/serializers.py`:

```python
class TeacherSerializer(PersonRules, serializers.ModelSerializer):
    class Meta:
        model = Teacher
        fields = ['id', 'full_name', 'phone', 'date_of_birth', 'is_active', 'monthly_salary']
```

`fields` is what the website can see. The rule for phone numbers is in `PersonRules`,
because students and teachers both use it:

```python
    def validate_phone(self, value):
        cleaned = re.sub(r'[\s().-]', '', value)
        if not re.fullmatch(r'\+?[0-9]{8,15}', cleaned):
            raise serializers.ValidationError('Enter a phone number with 8 to 15 digits.')
        return cleaned
```

- Line 2 removes spaces, brackets, dots and dashes.
- Line 3 asks: is it 8 to 15 digits, maybe with a `+` in front?
- Line 4 stops everything and sends the message, with code 400.
- Line 5 gives back the clean number, and this is what is saved.

Any function named `validate_` + a field name runs by itself. You don't need to call it.

## 4. models.py: the table

You saw this in lesson 3. Django also lets you ask for rows with Python instead of SQL:

| Python | Meaning |
|---|---|
| `Teacher.objects.all()` | All teachers |
| `Teacher.objects.filter(is_active=True)` | Only those who work now |
| `Teacher.objects.get(pk=5)` | The one with id 5 (`pk` means the id) |
| `Teacher.objects.count()` | How many |
| `Student.objects.filter(full_name__icontains='dara')` | Name contains "dara", big or small letters |
| `Enrollment.objects.filter(building__name='C1')` | Follow the foreign key: building's name is C1 |

The two lines `__` mean "go inside" or "compare in this way".

## Tests

`tests.py` has small programs that use the system and check the answers. For example:
"register the same student twice; the second time must be refused".
After you change something, run them. If you broke an old rule by accident, a test fails and tells you.

## Try it: ask Django questions

```powershell
cd d:\COERR_Demo\backend
.venv\Scripts\python manage.py shell
```

```python
from school.models import *
Student.objects.count()
Student.objects.filter(full_name__icontains='dara')
Enrollment.objects.filter(building__name='C1').count()
student = Student.objects.first()
student.full_name
student.enrollments.all()
```

These only read. Write `exit()` to leave.

## Check yourself

1. Staff type a wrong phone number. Which file refuses it?
2. Which file decides that `/api/levels/` exists?
3. You added a column to `Teacher` and ran `migrate`, but the page does not get it. Why?

<details><summary>Answers</summary>

1. `serializers.py`, in `validate_phone`.
2. `backend/school/urls.py`.
3. Its name is not in `fields` in `TeacherSerializer`.

</details>

Next: [Lesson 5: The frontend](05-frontend-vue.md)
