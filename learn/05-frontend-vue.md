# Lesson 5: The frontend (Vue)

## Three languages in the browser

| Language | Job | Like a house |
|---|---|---|
| HTML | What is on the page: titles, boxes, buttons | The walls and doors |
| CSS | How it looks: colour, size, position | The paint |
| JavaScript | What happens when you click | The electricity |

**Vue** helps us use them together. **Tailwind** lets us write CSS as short words inside the HTML.

## A Vue file

Each `.vue` file has two parts. This small example is not in the project:

```html
<script setup>
import { ref } from 'vue'

const count = ref(0)
</script>

<template>
  <p>You clicked {{ count }} times</p>
  <button class="btn" @click="count++">Click me</button>
</template>
```

- `<script setup>` is the JavaScript: the data and the actions.
- `<template>` is the HTML: what you see.
- `{{ count }}` shows the value.
- `ref(0)` makes a value that Vue **watches**. When `count` changes, the page changes by itself.

This is the big idea of Vue: **you change the data, and Vue changes the page.**

In `<script>` you write `count.value`. In `<template>` you write only `count`.

## The words you will see most

| Code | Meaning | Example in this project |
|---|---|---|
| `ref(...)` | A value Vue watches | `const search = ref('')` |
| `computed(...)` | A value made from other values, always up to date | The rows of the teacher list |
| `watch(...)` | Do something when a value changes | Load again when the building changes |
| `v-if="..."` | Show only if true | The form shows only when it is open |
| `v-for="t in rows"` | Repeat for each one | One row for each teacher |
| `v-model="search"` | Connect a box with a value, both ways | The search box |
| `@click="edit(t)"` | When clicked, do this | The Edit button |
| `:disabled="busy"` | `:` means the value is JavaScript, not text | The button is off while saving |

## Real example: the teacher list

From `frontend/src/pages/TeachersPage.vue`:

```js
const rows = computed(() => {
  const text = search.value.trim().toLowerCase()
  return school.teachers
    .filter((t) => (showLeft.value || t.is_active) && (t.full_name.toLowerCase().includes(text) || t.phone.includes(text)))
    .map((t) => ({ ...t, classes: classes.value.filter((c) => c.teacher === t.id) }))
})
```

- `filter` keeps only the teachers that match what you typed.
- `map` adds each teacher's classes to them.
- It is `computed`, so it runs again each time you type a letter. Nobody has to press Search.

## Components: pieces you use again

A **component** is a `.vue` file used inside another one. For example, `FormField` is one box with its label
and its red error message. We wrote it once and use it in every form:

```html
<FormField label="Phone number" :error="fields.phone">
```

`label` and `error` are **props**: information you give to the component.

## Router: one address, one page

From `frontend/src/router.js`:

```js
        { path: 'teachers', name: 'teachers', component: TeachersPage },
```

"The address `/teachers` shows `TeachersPage`." The browser does not load a new website each time.
Vue only changes the middle part, so it feels fast.

## Store: data many pages need

Every page needs the buildings and the chosen building. We keep them in one place, `stores/school.js`.
This is a **store**, and the package is called Pinia.

From `frontend/src/stores/school.js`:

```js
    chooseBuilding(id) {
      this.buildingId = id
      localStorage.setItem('building', id)
    },
```

When you click **C2**, only `buildingId` changes. Every page that uses it changes by itself.
`localStorage` is a small notebook in the browser, so the computer remembers C2 tomorrow.

## Waiting for the server: async and await

The server needs a moment to answer. `await` means "wait for the answer, then continue":

```js
classes.value = await api('classes', { query: { intake } })
```

`try { ... } catch (e) { ... }` means "try this; if it fails, do that". We use it to show the red error message.

## Try it

1. Start the system and open **Students**.
2. Open `frontend/src/pages/StudentsPage.vue` and find `Name, phone or number`.
3. Change it to `Search here` and save the file. Look at the browser: it changed without a refresh.
4. Press `Ctrl + Z` and save, to put it back.

## Check yourself

1. What is the difference between `ref` and `computed`?
2. In `<script>`, why does `search = 'Dara'` not work?
3. Why do we keep the chosen building in a store?

<details><summary>Answers</summary>

1. You set a `ref` yourself. Vue calculates a `computed` from other values.
2. You must write `search.value = 'Dara'`. The `ref` is a container, and `.value` is what is inside.
3. Many pages need it. With one place, all pages always agree.

</details>

Next: [Lesson 6: One click, from start to end](06-one-click.md)
