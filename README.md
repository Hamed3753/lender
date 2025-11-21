# Equipment Borrowing — Take-Home Assignment

Welcome.  
This repository contains a take-home coding challenge for an internal **Equipment Borrowing Platform**.  
The goal is to evaluate both the **functionality** of your solution and the **quality of your engineering approach**.

---

## Process

1. **Read this file carefully** before starting the task.
2. **Create a new private GitHub or GitLab repository** and **add the following collaborators** so we can access it:
     - `danialkeimasi@gmail.com`
     - `omid_nasiriii@outlook.com`
     - `majid.shamoushaki@gmail.com`
3. **Push your completed code** to the repository.
4. **Share the repository URL** once you finish.
5. We will **review your submission** through a pull request.
6. You will be **notified by email** after the evaluation is complete.

⏱️ **Estimated time:** This task typically takes between **4 hours and 2 days**, depending on your familiarity with the tools and frameworks used.  
You are encouraged to take the time you need — do some R&D if necessary — as long as your final solution reflects understanding and thoughtful design.

🧰 **Freedom of approach:** You are free to use **any tools, libraries, or approaches** you prefer, as long as you can explain your decisions clearly and understand their implications.

---

## Evaluation Criteria

Our goal is to understand how you approach problems and structure your code, not just whether the program runs.  
Functionality is important, but clarity, maintainability, and design quality matter just as much.

We will evaluate your work based on:

- Code structure, readability, and formatting
- Adherence to Python and Django best practices
- Use of appropriate design patterns and abstractions
- Performance, reliability, and scalability
- Extensibility and maintainability
- Test coverage and test quality
- Documentation and commit clarity

You may add any models, dependencies, or helper modules you find necessary.  
Authentication and authorization are **not required** for this assignment.

---

## Submission Guidelines

### Setup

You need **Python 3.13**. After cloning the project, install dependencies with either:

```bash
pip install -r requirements.txt
```

or

```bash
poetry install
```

Then apply migrations and load some sample data:

```bash
./manage.py migrate
python load_sample_data.py
```

### Deliverables

- Fork or clone this project and complete the required tasks.
- Keep commits meaningful, concise, and logically grouped.
- Document assumptions, trade-offs, or shortcuts in a short `NOTES.md` file (optional).
- Run all existing and new tests before submitting; include the command and output in your notes.

---

## Tasks Overview

Before you begin, review the project structure, models, and provided APIs.
Each task builds upon the previous ones, so aim for clean, testable, and production-ready code.

---

### Task 01 – Fix Failing Receive Tests

Tests in `apps/borrow/tests/test_receive.py` are currently failing.
Identify the cause and make the necessary changes so that all tests pass successfully.

---

### Task 02 – Complete Reservation Logic

A teammate drafted the reservation endpoint but left the business logic unfinished.
There is a placeholder function `borrow/services.py::user_reserves_equipment` that you need to complete.

Your task:

1. Implement the reservation logic in `user_reserves_equipment`.
2. Each user can have **at most three** equipment items that are either **reserved or borrowed** at any time.
3. Add unit tests for the reservation endpoint in `apps/borrow/tests/test_reserve.py`.

---

### Task 03 – Management Command: Notify Owners of Overdue Equipment

Create a Django management command (e.g., `notify_overdue_equipment`) that:

- Groups users who have overdue equipment returns
- For each overdue user, notifies the owner of the affected equipment by calling `EquipmentNotification.send(...)`
- Includes the total number of overdue items per user in the message delivered to the owner
- Uses optimized database queries (avoid N+1 queries and redundant lookups)
- You are allowed to change the schema to optimize the database queries if needed.

---

## After Submission

If your solution is **accepted**, we will schedule a **review session** with you.

This session is intentionally **scheduled with extra time** — not because we expect it to be long, but to give you space to think, explain, and share your reasoning calmly.

---

Good luck — and enjoy the challenge!
