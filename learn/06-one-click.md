# Lesson 6: One click, from start to end

This is the most important lesson. We follow **Save teacher** through the whole system.
Open each file and read the real code while you follow.

You open **Teachers > New teacher**, type `Sok Dara` and `012 345 678`, and click **Save teacher**.

### Step 1. The form notices the click

File: `frontend/src/pages/TeachersPage.vue`

```html
    <form v-if="form" class="panel max-w-lg space-y-4 p-6" @submit.prevent="save">
```

`@submit.prevent="save"` means: when the form is sent, run the function `save`,
and **prevent** the browser from loading the page again.

Because of `v-model`, what you typed is already in `form`.

### Step 2. `save` calls the API

Same file, in the function `save`:

```js
    await api(id ? `teachers/${id}` : 'teachers', { method: id ? 'PATCH' : 'POST', body: { ...rest, date_of_birth: rest.date_of_birth || null } })
```

`id ? A : B` means "if there is an id then A, else B". A new teacher has no id, so it sends `POST` to `teachers`.

### Step 3. The request leaves the browser

File: `frontend/src/api.js`

```js
    response = await fetch(`/api/${path}/${params.size ? `?${params}` : ''}`, {
```

`fetch` is the browser's own tool for sending requests. What travels is this:

```
POST /api/teachers/
{"full_name": "Sok Dara", "phone": "012 345 678", "is_active": true, "date_of_birth": null}
```

### Step 4. Django finds who answers

`config/urls.py` sees `api/` and passes it to `school/urls.py`. That file sees `teachers` and chooses `TeacherViewSet`.

Before anything else, Django checks: is this person logged in as staff? If not, it answers **403** and stops here.

### Step 5. The serializer checks

File: `backend/school/serializers.py`

`validate_phone` changes `012 345 678` to `012345678` and accepts it.
If the phone were `123`, Django would answer **400** with this, and nothing would be saved:

```json
{"phone": ["Enter a phone number with 8 to 15 digits."]}
```

### Step 6. The model saves

Django writes the SQL for us and sends it to MySQL. It is similar to this:

```sql
INSERT INTO school_teacher (full_name, phone, ...) VALUES ('Sok Dara', '012345678', ...);
```

MySQL saves the row and gives it an id, for example 5.

### Step 7. The answer goes back

Django answers **201** with the new teacher, now with an id.

### Step 8. The page changes

Back in `save`:

```js
    form.value = null
    await school.load()
```

- `form.value = null` closes the form, because of `v-if="form"`.
- `school.load()` reads the lists again, so the store has the new teacher.
- Vue sees that the data changed, and shows Sok Dara in the list.

All eight steps usually take less than one second.

## The picture

```
 TeachersPage.vue   save()
        |
     api.js         fetch  -------- POST /api/teachers/ -------->  config/urls.py
                                                                   school/urls.py
                                                                        |
                                                                   views.py        logged in? else 403
                                                                        |
                                                                   serializers.py  correct?   else 400
                                                                        |
                                                                   models.py  -->  MySQL
        |                                                               |
 school.load()  <----------------- 201 + the new teacher ---------------+
        |
 the list on the screen
```

**Every button that saves something in this system works like this.** If you understand this lesson,
you can follow any other button by yourself.

## Finding a problem

When something does not work, ask: **at which step did it stop?** Press `F12` and look at **Network**.

| What you see | Look here |
|---|---|
| No request at all | The page (steps 1 to 3). Read **Console** in `F12` |
| 400 | The rules in `serializers.py` or `views.py`. Read **Response** for the reason |
| 403 | Login, or this is only for the boss |
| 404 | The address in `urls.py`, or the id does not exist |
| 500 | A mistake in Django. Read the Django terminal: the last line says what happened |
| 200 or 201, but the page is the same | The page did not load the data again (step 8) |

## Try it

1. Open `F12`, then **Network**, then **Teachers > New teacher**.
2. Type a name and the phone `123`. Click Save. Click the red line `teachers` and read **Response**. This is step 5.
3. Correct the phone and save. Now it says **201**. This is step 7.
4. Look at the request that comes after it, `teachers` with **200**. This is step 8, `school.load()`.

This adds a real teacher to your practice database. To remove it, use http://127.0.0.1:8000/admin/.

## Check yourself

1. The page checks some things too, for example `required`. Why must Django check again?
2. Where does the new teacher's id come from?
3. What would happen without `school.load()`?

<details><summary>Answers</summary>

1. Someone can send a request without using our page. Only the backend can be trusted to protect the data.
2. MySQL gives it when the row is saved.
3. The teacher would be saved, but you would not see them until you refresh the page.

</details>

Next: [Lesson 7: The school's work in the code](07-school-work-in-code.md)
