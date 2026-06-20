# Understanding Drogon's Threading Model

Drogon is a fast C++ web app framework.

It's fast in part by not abstracting the underlying threading model away.

However, it also causes some confusion.

It's not uncommon to see issues and discussions about:

- Why responses are only sent after some blocking call
- Why calling a blocking networking function on the same event loop causes a deadlock
- Similar threading-related issues

This page aims to explain the exact conditions that cause them and how to avoid them.

## Event Loops and Threads

Drogon runs on a thread pool where each thread has its own event loop.

Event loops are at the core of Drogon.

Every Drogon application has at least two event loops:

- A main loop
- A worker loop

As long as you are not doing anything unusual:

- The main loop always runs on the main thread (the thread that started `main`)
- The main loop is responsible for starting all worker loops

Take the Hello World application as an example.

The line:

```cpp
app().run();
```

starts the main loop on the main thread.

Which in turn spawns three worker thread/event-loop pairs.

```cpp
#include <drogon/drogon.h>
using namespace drogon;

int main()
{
    app().registerHandler("/",
        [](const HttpRequest& req,
           std::function<void (const HttpResponsePtr &)> &&callback)
    {
        auto resp = HttpResponse::newHttpResponse();
        resp->setBody("Hello wrold");
        callback(resp);
    });

    app().addListener("0.0.0.0", 80800);
    app().setNumThreads(3);
    app().run();
}
```

The thread hierarchy looks like this:

```text
            .-------------.
            | app().run() | <main thread>
            :-------------:
                  |
            .-----v------.
            | MAIN LOOP  |
            :------------:
                  | Spawns
      .-----------+--------------.
      |           |              |
.-----v----.   .--v-------.  .---v----.
| Worker 1 |   | Worker 2 |  | etc... |
:----------:   :----------:  :--------:
 <thread 1>     <thread 2>   <thread ...>
```

The number of worker loops depends on numerous variables.

Namely:

- Number of HTTP server threads
- Number of non-fast DB connections
- Number of non-fast NoSQL connections

Each event loop is essentially a task queue with the following functionality:

### Responsibilities of an Event Loop

- Reads tasks from a task queue and executes them
- Accepts tasks submitted from any thread
- Task submission is lock-free
- Tasks execute one-by-one
- Maintains a deterministic execution order
- Handles network events it owns
- Executes timers
- Sleeps when idle

Example:

```cpp
trantor::EventLoop* loop = app().getLoop();

loop->queueInLoop([]{
    std::cout << "task1: I'm gonna wait for 5s\n";
    std::this_thread::sleep_for(5s);
    std::cout << "task1: hello!\n";
});

loop->queueInLoop([]{
    std::cout << "task2: world!\n";
});
```

Output:

```text
task1: I'm gonna wait for 5s
(wait 5 seconds)
task1: hello!
task2: world!
```

The second task is delayed because the first task blocks the event loop.

### Tip 1

**Don't call blocking IO in an event loop.**

Other tasks must wait until it completes.

---

## Network IO in Practice

Almost everything in Drogon is associated with an event loop.

Examples:

- TCP connections
- HTTP clients
- Database clients
- Cache clients

To avoid race conditions:

- All IO occurs in the associated event loop
- Calls from other threads are queued onto the correct event loop

This has important implications.

For example:

```cpp
app().registerHandler("/send_req",
    [](const HttpRequest& req,
       std::function<void (const HttpResponsePtr &)> &&callback)
{
    auto client =
        HttpClient::newHttpClient(
            "https://drogon.org",
            app().getLoop());

    auto request =
        HttpRequest::newHttpRequest();

    client->sendRequest(
        request,
        [](ReqResult result,
           const HttpResponse& resp)
    {
        // Runs on the main thread
    });
});
```

The handler executes on an HTTP worker thread.

The HTTP client's callback executes on the main loop.

Therefore callback code may not run on the same thread that initiated the request.

This can clog event loops if not handled carefully.

Examples:

- Creating many HTTP clients on the main loop
- Sending all outgoing requests through one loop
- Running expensive computation in DB callbacks

These can delay unrelated work.

### Tip 2

**Be aware where computations run.**

Heavy computations can significantly reduce throughput.

---

## Deadlocking the Event Loop

Understanding Drogon's design makes event-loop deadlocks easy to identify.

A deadlock occurs when:

1. A request is submitted to an event loop
2. The same event loop waits synchronously for the result

The synchronous API behaves exactly like this.

Example:

```cpp
app().registerHandler("/dead_lock",
    [](const HttpRequest& req,
       std::function<void (const HttpResponsePtr &)> &&callback)
{
    auto currentLoop =
        app().getIOLoops()
            [app().getCurrentThreadIndex()];

    auto client =
        HttpClient::newHttpClient(
            "https://drogon.org",
            currentLoop);

    auto request =
        HttpRequest::newHttpRequest();

    auto resp =
        client->sendRequest(request);

    // DEADLOCK!
});
```

Visualization:

```text
     Some loop
   .------------.
   | new client |
   | new request|
   |send request|
 .->WAIT resp---+-.
 | |  ....      | |
?| |            | |
?| |------------| |
?| |            | |
?| |            | |
?| |            | |
?| |            | |
 | |            | |
 | |            | |
 | |            | |
 | |            | |
 | |            | |
 | |            | |
 | |------------| |
 | | read resp  | |
 :-+-         <-+-:
   | oops       |
   | deadlock   |
   :------------:
```

The same principle applies to:

- Database clients
- Redis clients
- NoSQL clients
- Any asynchronous service

Fortunately non-fast DB clients run on dedicated threads.

Therefore synchronous DB queries are safe from HTTP handlers.

However they are **not** safe from callbacks running on the same DB thread.

### Tip 3

**Synchronous APIs are dangerous for both performance and safety.**

Avoid them whenever possible.

If you must use them:

- Ensure the client runs on a different thread

---

## Fast DB Clients

Drogon is designed with performance as the primary goal.

Fast DB clients share HTTP server threads.

Advantages:

- No cross-thread request submission
- No context switching
- Better performance

Disadvantages:

- Synchronous queries cannot be used
- They will deadlock the event loop

---

## Coroutines to the Rescue

A long-standing challenge in Drogon has been:

- Async APIs are efficient but cumbersome
- Sync APIs are easy but slower and potentially dangerous

Example asynchronous code:

```cpp
auto db = app().getDbClient();

db->execSqlAsync(
    "INSERT......",
    [db, callback](auto result)
{
    db->execSqlAsync(
        "UPDATE .......",
        [callback](auto result)
    {
        // Handle success
    },
    [callback](const DbException& e)
    {
        // Handle failure
    });
},
[callback](const DbException& e)
{
    // Handle failure
});
```

Compared to synchronous code:

```cpp
db->execSqlSync("INSERT.....");
db->execSqlSync("UPDATE.....");
```

Coroutines provide the best of both worlds.

Example:

```cpp
co_await db->execSqlCoro("INSERT.....");
co_await db->execSqlCoro("UPDATE.....");
```

This looks synchronous while remaining fully asynchronous.

Benefits:

- Easier to read
- Easier to debug
- Maintains async performance
- Avoids callback nesting

Coroutines are supported with:

- GCC >= 11
- MSVC >= 16.25

They are strongly recommended by the maintainers.

Coroutines are not magic, however.

They do not automatically solve:

- Event loop clogging
- Race conditions
- Poor thread placement decisions

But they make asynchronous code significantly easier to reason about.

### Tip 4

**Use coroutines whenever possible.**

---

## Summary

- Use C++20 coroutines whenever possible
- Use Fast DB connections when appropriate
- Synchronous APIs can slow down or deadlock event loops
- If you must use synchronous APIs, ensure they are associated with a different thread
- Never block an event loop with long-running tasks or blocking IO
- Be conscious of where callbacks execute
