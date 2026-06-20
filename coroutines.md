# Coroutines

Drogon supports C++ coroutines starting from version 1.4.

They provide a way to flatten the control flow of asynchronous calls, i.e. escaping the callback hell.

With it, asynchronous programming becomes as easy as synchronous programming.

## Terminology

This page isn't intended to explain what a coroutine is nor how it works, but to show how to use coroutines in Drogon.

The usual vocabulary tends to get messy as subroutines (functions) use the same terminology as coroutines do, yet they have slightly different meanings.

The fact that C++ coroutines can act as if they are functions doesn't help either.

To reduce confusion, we'll use the terminology that follows. It is by no means perfect, but it is good enough.

### Coroutine

A function that can suspend execution then resume.

### Return

A function finishing execution and giving a return value to its caller.

Or a coroutine generating a resumable object, which can be used to resume the coroutine.

### Yielding

When a coroutine generates a result for the caller.

### co-return

A coroutine yields and then exits.

### (co-)awaiting

The thread is waiting for a coroutine to yield.

The framework is free to use the thread for other purposes while awaiting.

## Enabling Coroutines

The coroutine feature in Drogon is header-only.

This means the application can use coroutines even if Drogon is built without coroutine support.

How to enable coroutines depends on the compiler used.

### GCC >= 10

Enable with:

```bash
-std=c++20 -fcoroutines
```

### MSVC

Tested on MSVC 19.25.

Enable with:

```text
/std:c++latest
```

and `/await` must **not** be set.

### Notes

Drogon's implementation of coroutines won't work on Clang (as of Clang 12.0).

GCC 11 enables coroutines by default when C++20 is enabled.

Though GCC 10 does compile coroutines, it contains a compiler bug causing nested coroutine frames not being released, leading to potential memory leaks.

## Using Coroutines

Each and every coroutine in Drogon is suffixed with `Coro`.

Examples:

```cpp
db->execSqlSync()
```

becomes

```cpp
db->execSqlCoro()
```

and

```cpp
client->sendRequest()
```

becomes

```cpp
client->sendRequestCoro()
```

All coroutines return an awaitable object.

Then `co_await` on the object results in a value.

The framework is free to use the thread to process IO and tasks while awaiting results to arrive.

The code looks synchronous, but is in fact asynchronous.

### Example: Querying Number of Users

```cpp
app.registerHandler("/num_users",
    [](HttpRequestPtr req,
       std::function<void(const HttpResponsePtr&)> callback) -> Task<>
{
    auto sql = app().getDbClient();

    try
    {
        auto result =
            co_await sql->execSqlCoro(
                "SELECT COUNT(*) FROM users;");

        size_t num_users =
            result[0][0].as<size_t>();

        auto resp =
            HttpResponse::newHttpResponse();

        resp->setBody(
            std::to_string(num_users));

        callback(resp);
    }
    catch(const DrogonDbException &err)
    {
        auto resp =
            HttpResponse::newHttpResponse();

        resp->setBody(
            err.base().what());

        callback(resp);
    }

    co_return;
}
```

### Important Points

- Any handler that calls a coroutine **must return a resumable**
- The handler itself becomes a coroutine
- `co_return` replaces `return`
- Most parameters should be passed by value

A resumable is an object following the coroutine standard.

If you want the coroutine to yield something typed `T`, then the return type should be:

```cpp
Task<T>
```

### Why Pass By Value?

Passing most parameters by value is a direct consequence of coroutines being asynchronous.

It's impossible to track when a reference goes out of scope because:

- The object may be destroyed while the coroutine is waiting
- The reference may live on another thread
- The object may be destroyed while the coroutine is executing

### Returning Responses Directly

Instead of using callbacks, one may use `co_return`.

This is supported but may cause up to 8% lower throughput under certain conditions.

Consider whether the performance tradeoff is acceptable.

Example:

```cpp
app.registerHandler("/num_users",
    [](HttpRequestPtr req)
        -> Task<HttpResponsePtr>
{
    auto sql = app().getDbClient();

    try
    {
        auto result =
            co_await sql->execSqlCoro(
                "SELECT COUNT(*) FROM users;");

        size_t num_users =
            result[0][0].as<size_t>();

        auto resp =
            HttpResponse::newHttpResponse();

        resp->setBody(
            std::to_string(num_users));

        co_return resp;
    }
    catch(const DrogonDbException &err)
    {
        auto resp =
            HttpResponse::newHttpResponse();

        resp->setBody(
            err.base().what());

        co_return resp;
    }
}
```

### WebSocket Controllers

Calling coroutines from WebSocket controllers isn't supported yet.

Feel free to open an issue if you need this feature.

## Common Pitfalls

There are some common pitfalls you may encounter when using coroutines.

### Launching Coroutines with Lambda Capture from a Function

Lambda captures and coroutines have separate lifetimes.

A coroutine lives until the coroutine frame is destroyed.

Lambdas commonly destruct immediately after being called.

Due to the asynchronous nature of coroutines, the coroutine lifetime can be much longer than the lambda.

For example:

```cpp
app().getLoop()->queueInLoop([num] -> AsyncTask {
    auto db = app().getDbClient();

    co_await db->execSqlCoro(
        "DELETE FROM customers "
        "WHERE last_login < CURRENT_TIMESTAMP "
        "- INTERVAL $1 DAY",
        std::to_string(num));

    LOG_INFO
        << "Remove old customers that have "
        << "no activity for more than "
        << num
        << " days";
});
```

**BAD — this will crash**

The lambda object and its captures are destroyed right after awaiting.

### Correct Solution

Drogon provides `async_func` to ensure the lambda lifetime is preserved.

```cpp
app().getLoop()->queueInLoop(
    async_func([num] -> Task<void> {

        auto db = app().getDbClient();

        co_await db->execSqlCoro(
            "DELETE FROM customers "
            "WHERE last_login < CURRENT_TIMESTAMP "
            "- INTERVAL $1 DAY",
            std::to_string(num));

        LOG_INFO
            << "Remove old customers that have "
            << "no activity for more than "
            << num
            << " days";

    }));
```

**GOOD**

## Passing/Capturing References into Coroutines from Functions

It is good practice in C++ to pass objects by reference to reduce unnecessary copies.

However, passing by reference into a coroutine from a regular function commonly causes issues.

This is because coroutines are asynchronous and can outlive the function that created them.

### Bad Example

```cpp
void removeCustomers(const std::string& customer_id)
{
    async_run([&customer_id] {

        auto db = app().getDbClient();

        co_await db->execSqlCoro(
            "DELETE FROM customers "
            "WHERE customer_id = $1",
            customer_id);

        co_await db->execSqlCoro(
            "DELETE FROM orders "
            "WHERE customer_id = $1",
            customer_id);
    });
}
```

**BAD**

Do not pass or capture objects by reference into a coroutine unless you are sure the object will outlive the coroutine.

### Good Example

```cpp
Task<> removeCustomers(
    const std::string& customer_id)
{
    auto db = app().getDbClient();

    co_await db->execSqlCoro(
        "DELETE FROM customers "
        "WHERE customer_id = $1",
        customer_id);

    co_await db->execSqlCoro(
        "DELETE FROM orders "
        "WHERE customer_id = $1",
        customer_id);
}
```

```cpp
Task<> findUnwantedCustomers()
{
    auto db = app().getDbClient();

    auto list =
        co_await db->execSqlCoro(
            "SELECT customer_id "
            "FROM customers "
            "WHERE customer_score < 5;");

    for(const auto& customer : list)
    {
        co_await removeCustomers(
            customer["customer_id"]
                .as<std::string>());
    }
}
```

Passing a const reference between coroutines is perfectly fine and preferred when appropriate because the coroutine framework manages the lifetime correctly.
