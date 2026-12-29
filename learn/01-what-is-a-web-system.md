# Lesson 1: What is a web system?

## A restaurant

A web system works like a restaurant:

| Restaurant | Web system | In this project |
|---|---|---|
| The table and menu, where the customer sits | **Frontend**: the pages you see and click | Vue |
| The waiter, who carries orders and food | **API**: carries requests and answers | `/api/...` addresses |
| The kitchen, which follows rules and prepares food | **Backend**: checks the rules and does the work | Django |
| The storeroom, where everything is kept | **Database**: keeps the data | MySQL |

The customer never walks into the storeroom. In the same way, the page **never** touches the database.
It must always ask the backend.

```
   You
    |  click
    v
 Browser (Vue)  ---- request ---->  Django  ---- SQL ---->  MySQL
                <--- response ----          <--- rows ----
```

## Why not only one part?

- If the page could change the database itself, anyone could change any payment. The backend protects the data.
- Three offices can use the same data, because there is only one database.
- You can change how a page looks without touching the data.

## Request and response

Everything on the web is a **request** (a question) and a **response** (an answer).

A request has:

| Part | Example | Meaning |
|---|---|---|
| Method | `GET` | What to do |
| Address | `/api/teachers/` | With what |
| Body | `{"full_name": "Sok Dara"}` | The information you send (not always) |

The methods used in this project:

| Method | Meaning | Example |
|---|---|---|
| `GET` | Read | Show the teachers |
| `POST` | Make something new | Add a teacher, take a payment |
| `PATCH` | Change a part | Correct a phone number |
| `DELETE` | Remove | Remove a level |

A response has a **status code** and usually some data:

| Code | Meaning |
|---|---|
| 200 | OK |
| 201 | OK, something new was made |
| 400 | You sent something wrong (for example a bad phone number) |
| 403 | You are not allowed |
| 404 | It does not exist |
| 429 | Too many tries. Wait |
| 500 | The server has a problem. This is a mistake in the code or the setup |

## JSON

The frontend and backend send data to each other as **JSON**. It is only text, written in a clear way:

```json
{
  "id": 1,
  "full_name": "Sok Dara",
  "is_active": true,
  "date_of_birth": null
}
```

`"text"` has quotes, numbers don't, `true`/`false` is yes/no, and `null` means empty.
A list uses square brackets: `[ ... , ... ]`.

## localhost and ports

- **`localhost`** means "this computer". `http://localhost:5173` works only on your own computer.
- A **port** is a door number. One computer can run many programs, and each uses its own door.

| Port | Program |
|---|---|
| 5173 | Vue (you open this one) |
| 8000 | Django |
| 3306 | MySQL |

## Try it

1. Start the system and log in.
2. Press `F12` in the browser, then click **Network**.
3. Click **Teachers** in the menu.
4. Click a line such as `classes`. Look at **Headers** for the method and status code, and **Response** for the JSON.

You are now watching the waiter carry the orders. Every web developer uses this tool every day.

## Check yourself

1. Which part is allowed to talk to MySQL?
2. You press Save and get code 400. Is the server broken?
3. Why can't the C2 office open `http://localhost:5173` from its own computer?

<details><summary>Answers</summary>

1. Only the backend (Django).
2. No. The server works. It refused what you sent, for example because a phone number was too short.
3. `localhost` means "this computer". On the C2 computer, it means the C2 computer, and the system does not run there.

</details>

Next: [Lesson 2: Starting the project](02-starting-the-project.md)
