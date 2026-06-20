# Database - Automatic Batch Mode

## Overview

Automatic Batch Mode is a PostgreSQL performance optimization feature available in Drogon.

It only works when:

- PostgreSQL client library version **14 or newer** is installed.
- The underlying `libpq` library supports **Pipeline Mode**.

For all other databases and older PostgreSQL versions:

```text
Automatic Batch Mode is ignored.
```

---

# Pipeline Mode

To understand Automatic Batch Mode, you first need to understand:

```text
Pipeline Mode
```

introduced in PostgreSQL 14.

---

## What is Pipeline Mode?

Traditionally, database communication works like this:

```text
Send SQL #1
      ↓
Wait for Result #1
      ↓
Send SQL #2
      ↓
Wait for Result #2
      ↓
Send SQL #3
```

Each query must wait for the previous one to finish.

---

## Pipeline Mode Behavior

In pipeline mode:

```text
Send SQL #1
Send SQL #2
Send SQL #3
Send SQL #4
      ↓
Receive Results Later
```

Queries are sent immediately without waiting for previous results.

This is similar to:

```text
HTTP Pipelining
```

---

## Benefits

Pipeline mode provides:

- Reduced network latency
- Better connection utilization
- Higher throughput
- Increased concurrency
- Fewer database connections required

---

# Drogon Pipeline Support

Drogon added pipeline support in:

```text
Version 1.7.6+
```

---

## Automatic Detection

When Drogon starts:

```text
Check libpq
      ↓
Supports Pipeline?
      ↓
Yes → Enable Pipeline Mode
No  → Use Normal Mode
```

This process is automatic.

No additional configuration is required.

---

# Why Synchronization Points Exist

Even in pipeline mode, Drogon tries to preserve traditional database behavior.

By default:

```text
Every SQL Statement
=
Independent Transaction
```

---

## Example

```sql
SELECT * FROM users;
```

and

```sql
SELECT * FROM products;
```

are treated independently.

---

## Synchronization Point

To guarantee independence, Drogon inserts:

```text
Synchronization Points
```

between SQL statements.

Example:

```text
SQL #1
   ↓
SYNC
   ↓
SQL #2
   ↓
SYNC
   ↓
SQL #3
```

This ensures pipeline mode behaves similarly to non-pipeline mode.

---

# Performance Cost

Creating synchronization points is not free.

Each synchronization point introduces:

- Extra protocol overhead
- Additional coordination
- Reduced batching opportunities

This slightly reduces performance.

---

# Automatic Batch Mode

Automatic Batch Mode removes some synchronization points.

Instead of:

```text
SQL
SYNC
SQL
SYNC
SQL
SYNC
```

Drogon groups multiple statements:

```text
SQL
SQL
SQL
SQL
SYNC
```

This improves performance by reducing synchronization overhead.

---

# How It Works

Instead of creating a synchronization point after every statement, Drogon creates one only under specific conditions.

---

# Synchronization Rules

Within a single database connection, Drogon creates a synchronization point when:

---

## Rule 1

### End of EventLoop Iteration

A synchronization point is always created after the final SQL statement executed during an EventLoop cycle.

```text
Event Loop Iteration
      ↓
Last SQL
      ↓
SYNC
```

---

## Rule 2

### Database Write Operations

After statements that modify data:

```sql
INSERT
UPDATE
DELETE
```

Drogon creates a synchronization point.

```text
UPDATE
   ↓
SYNC
```

This helps reduce transaction-related side effects.

---

## Rule 3

### Large SQL Statements

After a large SQL statement:

```text
Large Query
      ↓
SYNC
```

a synchronization point is generated.

---

## Rule 4

### Maximum Consecutive SQL Count

Drogon tracks the number of statements since the previous synchronization point.

When a predefined limit is reached:

```text
SQL
SQL
SQL
SQL
SQL
      ↓
SYNC
```

a new synchronization point is created automatically.

---

# Implicit Transactions

An important consequence of Automatic Batch Mode:

All SQL statements between two synchronization points belong to the same implicit transaction.

---

## Example

```text
SYNC
 ↓
SELECT A
SELECT B
SELECT C
 ↓
SYNC
```

These statements execute inside the same transaction.

---

# Safety Concerns

Because multiple statements share a transaction:

```text
Automatic Batch Mode
≠
Fully Safe Mode
```

Statements that appear unrelated may affect each other.

---

# Problem 1

## Silent Rollbacks

Example:

```text
SQL A
SQL B
SQL C (Fails)
```

If:

```text
SQL C
```

fails,

the database may rollback:

```text
SQL A
SQL B
```

as well.

---

### User Impact

The application receives an error for:

```text
SQL C
```

but receives no explicit notification that:

```text
SQL A
SQL B
```

were rolled back.

This happens because:

```text
No Explicit Transaction
```

was created by the user.

---

# Problem 2

## Failure Propagation

Suppose:

```text
SQL A
SQL B (Fails)
SQL C
SQL D
```

All are inside the same batch.

Then:

```text
SQL C
SQL D
```

may also fail automatically.

---

## Result

A single failed query can affect:

```text
All Subsequent Queries
```

until the next synchronization point.

---

# Problem 3

## Write Detection is Heuristic

To decide when synchronization is needed, Drogon performs simple SQL keyword matching.

Example:

```sql
INSERT
UPDATE
DELETE
```

are recognized as write operations.

---

## Limitation

Not every write operation is obvious.

Example:

```sql
SELECT my_stored_procedure();
```

A stored procedure may modify data.

However Drogon sees:

```sql
SELECT
```

and may incorrectly classify it as a read query.

---

## Consequence

Synchronization may not occur when expected.

---

# Read-Only Queries Are Not Completely Safe

Many users assume:

```text
Read-Only Queries
=
Safe
```

but this is not always true.

---

## Example

A query might fail because of:

- Timeout
- Network issue
- Server error
- Resource limits

Example:

```sql
SELECT * FROM users;
```

---

## Result

If this query fails inside a batch:

```text
Subsequent Queries
```

may also fail.

Even though:

```text
No Data Was Modified
```

---

# Recommended Usage

Automatic Batch Mode is most suitable for:

```text
Read-Only
Non-Critical
High-Volume Queries
```

Examples:

- Analytics
- Reporting
- Search queries
- Dashboard statistics
- Cached data retrieval

---

# Not Recommended For

Avoid Automatic Batch Mode for:

- Financial transactions
- Payment systems
- Inventory management
- Critical business operations
- Data modification workflows

---

# Best Practice

Create a dedicated database client specifically for:

```text
Read-Only Queries
```

and enable Automatic Batch Mode only for that client.

Example:

```text
Default DbClient
      ↓
Critical Operations

Batch DbClient
      ↓
Read-Only Queries
```

This minimizes risk.

---

# Transactions Remain Safe

An important exception:

```cpp
Transaction
```

objects created from a batch-enabled DbClient are still safe.

---

## Why?

Transactions explicitly define:

```text
BEGIN
...
COMMIT
```

or

```text
ROLLBACK
```

boundaries.

Therefore:

```text
Automatic Batch Mode
does not compromise
transaction correctness.
```

---

# Enabling Automatic Batch Mode

## Method 1

### Programmatic Creation

When creating a PostgreSQL client:

```cpp
newPgClient(...)
```

set the third parameter to:

```cpp
true
```

Example:

```cpp
auto client =
    newPgClient(
        connectionInfo,
        connectionCount,
        true
    );
```

The final parameter enables:

```text
Automatic Batch Mode
```

---

## Method 2

### Configuration File

Inside the database client configuration:

```json
{
  "name": "batch_client",
  "rdbms": "postgresql",
  "auto_batch": true
}
```

---

## Configuration Option

```json
"auto_batch": true
```

enables Automatic Batch Mode.

---

# Performance vs Safety

| Feature | Normal Mode | Automatic Batch Mode |
|-----------|------------|----------------------|
| Pipeline Support | Yes | Yes |
| SQL Independence | Strong | Reduced |
| Synchronization Frequency | High | Lower |
| Performance | High | Higher |
| Rollback Isolation | Better | Worse |
| Failure Propagation | Minimal | Possible |
| Read-Only Workloads | Good | Excellent |
| Critical Workloads | Recommended | Not Recommended |

---

# Summary

Automatic Batch Mode is a PostgreSQL-specific performance optimization available when using:

```text
PostgreSQL 14+
```

with pipeline-enabled `libpq`.

Key features:

- Reduces synchronization points
- Increases batching efficiency
- Improves throughput
- Works automatically with Drogon's pipeline mode

However:

- SQL statements between synchronization points share an implicit transaction.
- Query failures can affect unrelated statements.
- Rollbacks may occur without explicit notification.
- Write detection is based on heuristics and is not perfect.

Recommended usage:

```text
Read-Only
Non-Critical
High-Concurrency Queries
```

Avoid using Automatic Batch Mode for business-critical database operations where strict isolation and predictable behavior are required.
