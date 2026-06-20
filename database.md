# Database - General

## Overview

Drogon includes a built-in database read/write engine designed around **non-blocking I/O** technology.

This allows database operations to work efficiently with Drogon's asynchronous architecture, enabling applications to achieve high concurrency and excellent performance.

Currently, Drogon supports:

- PostgreSQL
- MySQL
- SQLite3

---

# Supported Databases

## PostgreSQL

Drogon provides full support for PostgreSQL.

Requirements:

- PostgreSQL server
- PostgreSQL development libraries
- PostgreSQL header files

When Drogon is compiled, it automatically detects PostgreSQL development files and enables PostgreSQL support.

---

## MySQL

Drogon also supports MySQL databases.

Requirements:

- MySQL server
- MySQL development libraries
- MySQL header files

If the required libraries are detected during compilation, MySQL support is enabled automatically.

---

## SQLite3

SQLite3 is supported for lightweight applications.

Unlike PostgreSQL and MySQL, SQLite operates as an embedded database.

Example use cases:

- Desktop applications
- Small web applications
- Prototypes
- Local storage

SQLite asynchronous operations are implemented internally using a thread pool while maintaining the same API style as other databases.

---

# Database Architecture

Drogon's database system is built around the:

```cpp
DbClient
```

class.

---

# DbClient

`DbClient` is the core database abstraction in Drogon.

It is an abstract base class.

The actual implementation depends on the type of database being used:

```text
PostgreSQL
MySQL
SQLite3
```

---

## Connection Pool Concept

Unlike many traditional database libraries:

```text
1 DbClient ≠ 1 Database Connection
```

A `DbClient` can manage multiple database connections.

Therefore, it is more accurate to think of it as a:

```text
Connection Pool
```

rather than a single connection.

---

## Benefits of Connection Pools

Connection pools provide:

- Better performance
- Reduced connection overhead
- Improved scalability
- Efficient resource utilization

Instead of creating a new database connection for every request:

```text
Request
    ↓
Reuse Existing Connection
    ↓
Execute Query
```

---

# DbClient Interfaces

Drogon provides both:

## Synchronous Interfaces

```cpp
clientPtr->execSqlSync(...);
```

Characteristics:

- Blocking
- Easy to understand
- Simpler code

Drawbacks:

- Blocks the current thread
- Not ideal for high concurrency

---

## Asynchronous Interfaces

```cpp
clientPtr->execSqlAsync(...);
```

Characteristics:

- Non-blocking
- High performance
- Recommended for production

Benefits:

- Better scalability
- Efficient resource usage
- Fits Drogon's asynchronous design

---

# Blocking vs Non-Blocking

Drogon's asynchronous interfaces support both:

## Blocking Mode

```text
Request
    ↓
Wait
    ↓
Database Returns
    ↓
Continue
```

The thread remains occupied.

---

## Non-Blocking Mode

```text
Request
    ↓
Database Query Sent
    ↓
Thread Released
    ↓
Other Work Executes
    ↓
Database Result Arrives
    ↓
Callback Executes
```

This is the preferred approach in Drogon.

---

# Connection Selection

When an asynchronous query is executed:

```cpp
clientPtr->execSqlAsync(...);
```

Drogon performs the following steps:

```text
Query Request
      ↓
Find Idle Connection
      ↓
Execute Query
      ↓
Receive Result
      ↓
Invoke Callback
```

---

## Idle Connection Selection

If multiple idle connections exist:

```text
Connection 1
Connection 2
Connection 3
```

Drogon randomly selects one.

This helps distribute workload across the connection pool.

---

## No Idle Connection Available

If all connections are busy:

```text
Connection 1 → Busy
Connection 2 → Busy
Connection 3 → Busy
```

the query is placed into an internal queue.

```text
Query
    ↓
Pending Queue
```

---

## Query Queue Processing

Once a connection finishes its current operation:

```text
Connection Finished
      ↓
Fetch Pending Query
      ↓
Execute Query
```

This process is automatic and transparent to the developer.

---

# Typical Query Flow

```text
Application
      ↓
DbClient
      ↓
Connection Pool
      ↓
Database
      ↓
Result
      ↓
Callback
```

---

# Transactions

Drogon supports database transactions.

Transactions are created through a `DbClient`.

---

## Transaction Purpose

Transactions ensure that multiple database operations are treated as a single unit.

Typical properties:

- Atomicity
- Consistency
- Isolation
- Durability (ACID)

---

## Example Scenario

Money transfer:

```text
Deduct from Account A
Add to Account B
```

Both operations must succeed together.

---

# Transaction Class

Drogon's transaction type is:

```cpp
Transaction
```

---

## Relationship with DbClient

A transaction object behaves almost exactly like a `DbClient`.

Example:

```text
DbClient
      ↓
Create Transaction
      ↓
Execute Queries
```

Most interfaces are identical.

---

## Additional Feature

Transactions provide:

```cpp
rollback();
```

which allows undoing all operations performed within the transaction.

---

## Transaction Workflow

```text
Begin Transaction
        ↓
Execute Query
        ↓
Execute Query
        ↓
Execute Query
        ↓
Commit
```

or

```text
Begin Transaction
        ↓
Execute Query
        ↓
Error Occurs
        ↓
Rollback
```

---

# ORM Support

Drogon includes built-in support for:

```text
ORM
(Object Relational Mapping)
```

ORM allows developers to work with C++ objects instead of writing raw SQL statements.

---

# Model Generation

Drogon can automatically generate model classes from database tables.

This is done using:

```bash
drogon_ctl
```

The tool reads database metadata and generates corresponding C++ model source files.

---

## Example

Database table:

```sql
users
```

Generated model:

```cpp
Users
```

---

# Mapper

Generated models are managed using:

```cpp
Mapper<Model>
```

Example:

```cpp
Mapper<Users>
```

---

## Mapper Responsibilities

Mapper provides convenient interfaces for:

- Insert
- Select
- Update
- Delete

Without requiring manual SQL statements.

---

# CRUD Operations

## Create

Insert new records:

```text
INSERT
```

---

## Read

Query records:

```text
SELECT
```

---

## Update

Modify records:

```text
UPDATE
```

---

## Delete

Remove records:

```text
DELETE
```

---

# ORM Benefits

Using ORM provides:

- Less SQL code
- Better maintainability
- Type safety
- Faster development
- Reduced boilerplate

Instead of:

```sql
SELECT * FROM users
WHERE id = 1;
```

you work with:

```cpp
Mapper<Users>
```

and model objects.

---

# Choosing Between SQL and ORM

## Raw SQL

Advantages:

- Full database control
- Complex query support
- Maximum flexibility

Best for:

- Complex joins
- Analytics
- Performance tuning

---

## ORM

Advantages:

- Simpler code
- Faster development
- Less repetitive SQL

Best for:

- Standard CRUD operations
- Business applications
- Rapid development

---

# Database Layer Overview

```text
Application
     ↓
 Controller
     ↓
 DbClient / Transaction
     ↓
 ORM (Mapper<Model>)
     ↓
 Connection Pool
     ↓
 Database Server
```

---

# Summary

Drogon's database subsystem provides a high-performance, asynchronous database engine with built-in support for:

- PostgreSQL
- MySQL
- SQLite3

Core components include:

## DbClient

- Database abstraction layer
- Connection pool management
- Synchronous interfaces
- Asynchronous interfaces

## Transaction

- ACID-compliant operations
- Rollback support
- Similar API to DbClient

## ORM

- Automatic model generation
- CRUD operations through `Mapper<Model>`
- Reduced SQL boilerplate

For production applications, Drogon strongly recommends using:

```cpp
Asynchronous Non-Blocking Database Operations
```

to fully utilize the framework's high-concurrency architecture.
