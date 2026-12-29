# Relational Database Concepts Report

## AI-Assisted Software Development Internship

**Week 6 – Relational Databases and SQL Integration: Database Design**

---

# Objective

The objective of this activity was to understand how relational databases organize data and how a good design protects it from errors. This report covers tables, keys, relationships, constraints, and transactions.

---

# Why Use a Database?

The task manager from Week 4 stored its data in a JSON file. This works for small programs but has limits:

| Situation | JSON File | Relational Database |
| --------- | --------- | ------------------- |
| Changing one record | The whole file is written again | Only the required data is changed |
| Searching | All data is loaded and filtered in Python | The database runs a query |
| Data rules | Must be checked by the program | Can also be enforced by the database |
| Failed operation | The file may be incomplete | The transaction is rolled back |

A JSON file is still a good choice for configuration or for exchanging small amounts of data.

---

# Basic Terminology

| Term | Meaning |
| ---- | ------- |
| Table | A collection of records of the same kind |
| Row | One record |
| Column | One property of the records |
| Schema | The definition of the tables, columns, and rules |
| Query | A request to read or change data |

SQLite was used in this week. It stores the whole database in one file and does not need a separate server. Python supports it through the `sqlite3` standard library module.

---

# Primary and Foreign Keys

* A **primary key** identifies each row uniquely.
* A **foreign key** refers to a row in another table and creates a relationship between the tables.

The database of the task manager has two tables:

```text
weeks                      tasks
┌───────────┐             ┌───────────────┐
│ id (PK)   │ 1 ─────── n │ id (PK)       │
│ topic     │             │ week_id (FK)  │
└───────────┘             │ title         │
                          │ type          │
                          │ file_name     │
                          │ ai_model      │
                          │ reviewed      │
                          │ done          │
                          └───────────────┘
```

This is a **one-to-many** relationship: one week can have many tasks, but each task belongs to one week.

---

# Avoiding Repeated Data

Without a separate `weeks` table, the topic would be repeated in every task:

| title | week | topic |
| ----- | ---- | ----- |
| Write SQL report | 6 | Databases and SQL |
| Build task manager | 6 | Databases |

The same week now has two different topics, and it is not clear which one is correct. Storing each fact only once prevents this problem. This process is called **normalization**.

---

# Constraints

Constraints are rules that the database checks whenever data is changed.

| Constraint | Purpose | Example in the Project |
| ---------- | ------- | ---------------------- |
| `PRIMARY KEY` | Identifies a row | `tasks.id` |
| `FOREIGN KEY` | Requires an existing related row | `week_id` must exist in `weeks` |
| `NOT NULL` | Requires a value | Every task needs a title |
| `UNIQUE` | Prevents duplicates | Two tasks cannot have the same title |
| `CHECK` | Requires a condition to be true | `type` must be `code` or `report` |
| `DEFAULT` | Provides a value if none is given | New tasks are not done |

The Human-in-the-Loop rule from the learning agreement is also a constraint:

```sql
CONSTRAINT review_required
    CHECK (done = 0 OR ai_model IS NULL OR reviewed = 1)
```

A task can be completed only if no AI model was used or if a person has reviewed it. In Week 4, this rule existed only in the Python code. As a database constraint, it also applies when another program changes the data.

## Foreign Keys in SQLite

SQLite does not check foreign keys by default. The check must be enabled for every connection:

```sql
PRAGMA foreign_keys = ON;
```

---

# Transactions

A transaction groups several changes into one unit. Either all changes are saved (`COMMIT`) or none of them (`ROLLBACK`).

For example, if the third of five imported tasks is invalid, a rollback also removes the first two. The database does not remain in a half-finished state.

These guarantees are often described with the term **ACID**:

* **Atomicity:** All changes succeed or none are applied.
* **Consistency:** The defined rules remain valid.
* **Isolation:** Transactions running at the same time do not disturb each other.
* **Durability:** Committed data is still available after a crash.

---

# Learning Outcomes

This activity covered the following skills:

* Comparing file storage with a relational database.
* Designing tables with primary and foreign keys.
* Representing a one-to-many relationship.
* Avoiding repeated data through normalization.
* Enforcing rules with constraints.
* Explaining the purpose of transactions.

---

# Conclusion

A database schema describes more than the location of data. Its keys and constraints also define which data is valid. The next report shows how SQL is used to work with these tables.

---

# References

* [SQLite: CREATE TABLE](https://www.sqlite.org/lang_createtable.html)
* [SQLite: Foreign Key Support](https://www.sqlite.org/foreignkeys.html)
* [SQLite: Transactions](https://www.sqlite.org/lang_transaction.html)
