# Database - FastDbClient

## Overview

`FastDbClient` is a high-performance alternative to the standard `DbClient`.

Unlike `DbClient`, which maintains its own event loop, `FastDbClient` shares the same event loops used by:

- HTTP IO threads
- The main application thread

This design allows Drogon to implement database operations with minimal synchronization overhead and enables a largely lock-free architecture.

```text
Standard DbClient
      ↓
 Own Event Loop
      ↓
 Additional Synchronization

FastDbClient
      ↓
 Shares IO Event Loops
      ↓
 Lock-Free Design
      ↓
 Better Performance
```

---

# Performance Benefits

Under heavy workloads, benchmarks show that:

```text
FastDbClient
```

can provide approximately:

```text
10% - 20%
```

higher performance than the standard:

```text
DbClient
```

This improvement is most noticeable under:

- High concurrency
- Large request volumes
- Database-intensive applications

---

# Creating FastDbClient

A FastDbClient can be created in two ways:

## 1. Configuration File

Inside the database client configuration:

```json
{
  "name": "default",
  "rdbms": "postgresql",
  "is_fast": true
}
```

Setting:

```json
"is_fast": true
```

tells Drogon to create a FastDbClient.

---

## 2. Programmatically

Using:

```cpp
app().createDbClient(...)
```

with the final parameter set to:

```cpp
true
```

Example:

```cpp
auto client =
    app().createDbClient(
        "postgresql",
        host,
        port,
        dbName,
        user,
        password,
        connectionNumber,
        "",
        true
    );
```

The last argument:

```cpp
true
```

enables FastDbClient mode.

---

# Internal Architecture

Unlike a normal DbClient, Drogon creates:

```text
One FastDbClient
Per Event Loop
```

---

## Event Loops

FastDbClient instances are created for:

- Every IO thread
- The main event loop

Therefore:

```text
Total Event Loops
=
threads_num + 1
```

---

## Database Connections

Each FastDbClient manages:

```text
connection_number
```

database connections internally.

---

## Total Connections Formula

The total number of database connections becomes:

```text
(threads_num + 1)
×
connection_number
```

---

### Example

Suppose:

```json
{
  "threads_num": 8,
  "connection_number": 5
}
```

Then:

```text
(8 + 1) × 5
= 45 Connections
```

Total database connections:

```text
45
```

---

# Getting a FastDbClient

Use:

```cpp
orm::DbClientPtr
getFastDbClient(
    const std::string &name =
    "default"
);
```

or

```cpp
auto client =
    drogon::app()
        .getFastDbClient(
            "default"
        );
```

---

# Thread Restriction

This is one of the most important FastDbClient rules.

The following call:

```cpp
app().getFastDbClient(...)
```

must be executed only inside:

- An IO event loop thread
- The main event loop thread

---

## Valid Usage

Examples:

### Controller Handlers

```cpp
void MyCtrl::get(...)
{
    auto client =
        app().getFastDbClient();
}
```

---

### Filters

```cpp
void LoginFilter::doFilter(...)
{
    auto client =
        app().getFastDbClient();
}
```

---

### Middleware

```cpp
void MyMiddleware::invoke(...)
{
    auto client =
        app().getFastDbClient();
}
```

---

## Invalid Usage

Using FastDbClient inside arbitrary worker threads:

```cpp
std::thread([]()
{
    auto client =
        app().getFastDbClient();
});
```

is invalid.

---

### What Happens?

Outside supported threads:

```text
getFastDbClient()
```

returns:

```cpp
nullptr
```

or behaves unpredictably.

---

# Usage

Using FastDbClient is nearly identical to using:

```cpp
DbClient
```

Most APIs are the same.

Example:

```cpp
auto client =
    app().getFastDbClient();

client->execSqlAsync(
    "select * from users",
    ...
);
```

---

# Important Limitations

Although the API is similar, FastDbClient has several important restrictions.

---

# Limitation 1

## Only Use in Event Loop Threads

Both obtaining and using FastDbClient must occur in:

- IO event loop threads
- Main event loop thread

---

### Why?

FastDbClient relies on:

```text
Lock-Free Internal Design
```

Using it from arbitrary threads breaks those assumptions.

---

### Consequences

Possible results:

- Crashes
- Deadlocks
- Corrupted state
- Undefined behavior

---

# Limitation 2

## Never Use Blocking Interfaces

Do not use:

```cpp
execSqlSync(...)
```

or any blocking operation.

---

### Why?

The current thread is responsible for:

```text
Database IO Processing
```

If that thread blocks:

```text
Database Result
      ↓
Needs Event Loop
      ↓
Event Loop Blocked
      ↓
Result Never Arrives
```

---

### Permanent Deadlock

```text
Waiting for Result
      ↓
Result Needs Current Thread
      ↓
Current Thread Blocked
      ↓
Deadlock
```

Because of this:

```text
Never call synchronous APIs on FastDbClient.
```

---

# Limitation 3

## Synchronous Transactions Are Disabled

Normal DbClient allows:

```cpp
newTransaction()
```

using a synchronous interface.

---

### Problem

If all connections are busy:

```text
Wait for Free Connection
```

This can block.

Blocking is forbidden for FastDbClient.

---

### Result

FastDbClient's synchronous transaction creation interface returns:

```cpp
nullptr
```

instead of blocking.

---

## Correct Approach

Use:

```cpp
Asynchronous Transaction Creation
```

instead.

---

# Limitation 4

## ORM Mapper Must Be Asynchronous

Suppose:

```cpp
Mapper<Users> mapper(
    fastClient
);
```

---

### Avoid

```cpp
mapper.findAll();
mapper.insert();
mapper.update();
```

when using synchronous versions.

---

### Use

```cpp
mapper.findAll(
    resultCallback,
    exceptionCallback
);
```

and other asynchronous APIs.

---

# Callback Behavior

A useful property of FastDbClient is that callbacks execute in the same IO thread.

Example:

```cpp
client->execSqlAsync(
    "...",
    [](const Result &r)
    {
        // callback
    },
    ...
);
```

The callback runs in the current event loop thread.

---

## Nested Queries

Because callbacks remain inside the same event loop:

```cpp
client->execSqlAsync(
    "...",
    [client](const Result &r)
    {
        client->execSqlAsync(
            "...",
            ...
        );
    },
    ...
);
```

This pattern is safe.

---

# Recommended Usage Pattern

```text
Controller
      ↓
Get FastDbClient
      ↓
Async Query
      ↓
Callback
      ↓
Async Query
      ↓
Callback
      ↓
Return Response
```

---

# FastDbClient vs DbClient

| Feature | DbClient | FastDbClient |
|----------|----------|-------------|
| Separate Event Loop | Yes | No |
| Shares IO Event Loop | No | Yes |
| Lock-Free Design | No | Mostly Yes |
| Synchronous Queries | Supported | Not Recommended |
| Blocking APIs | Allowed | Forbidden |
| Synchronous Transactions | Supported | Disabled |
| Async Transactions | Supported | Supported |
| ORM Sync Interfaces | Supported | Not Recommended |
| ORM Async Interfaces | Supported | Recommended |
| Performance | High | Higher |

---

# When To Use FastDbClient

FastDbClient is ideal when:

- Building high-concurrency applications
- Using asynchronous programming throughout the project
- Maximizing throughput
- Avoiding thread synchronization overhead

Examples:

- REST APIs
- Real-time services
- High-traffic web applications
- Microservices

---

# When To Use Standard DbClient

Use standard DbClient if:

- Existing code relies heavily on synchronous queries
- You need blocking database operations
- Simplicity is more important than maximum performance

---

# Best Practices

## Always Use Async APIs

```cpp
execSqlAsync(...)
```

instead of:

```cpp
execSqlSync(...)
```

---

## Create Async Transactions

Use:

```cpp
newTransactionAsync(...)
```

instead of synchronous transaction creation.

---

## Use Async ORM

```cpp
Mapper<Model>
```

with asynchronous methods only.

---

## Stay in Event Loop Threads

Only use FastDbClient from:

- Controllers
- Filters
- Middleware
- Drogon callbacks

---

# Summary

`FastDbClient` is Drogon's high-performance database client designed for maximum throughput.

Key characteristics:

- Shares event loops with HTTP IO threads
- Uses a lock-free architecture
- Provides 10–20% performance improvements under heavy load
- Creates one client per event loop
- Supports asynchronous database operations
- Supports asynchronous transactions
- Supports ORM integration

Important restrictions:

- Must only be used in Drogon event loop threads
- Never use blocking interfaces
- Never use synchronous database operations
- Never use synchronous ORM operations
- Use asynchronous transactions only

For highly concurrent Drogon applications, `FastDbClient` is the recommended database client.
