# Redis

Drogon supports Redis, a very fast, in-memory data store, which could be used as a database cache or a message broker.

Like everything in Drogon, Redis connections are asynchronous. This ensures Drogon runs with very high concurrency even under heavy load.

Redis support depends on the `hiredis` library. Redis support won't be available if `hiredis` is not available when building Drogon.

## Creating a Client

Redis clients can be created and retrieved programmatically through `app()`.

```cpp
app().createRedisClient("127.0.0.1", 6379);
...
// After app.run()
RedisClientPtr redisClient = app().getRedisClient();
```

Redis clients can also be created via the configuration file.

```json
"redis_clients": [
    {
        //name: Name of the client,'default' by default
        //"name":"",
        //host: Server IP, 127.0.0.1 by default
        "host": "127.0.0.1",

        //port: Server port, 6379 by default
        "port": 6379,

        //passwd: '' by default
        "passwd": "",

        //db index: 0 by default
        "db": 0,

        //is_fast: false by default, if it is true, the client is faster but user can't call any synchronous interface of it and can't use it outside of the IO threads and the main thread.
        "is_fast": false,

        //number_of_connections: 1 by default, if the 'is_fast' is true, the number is the number of connections per IO thread, otherwise it is the total number of all connections.
        "number_of_connections": 1,

        //timeout: -1.0 by default, in seconds, the timeout for executing a command.
        //zero or negative value means no timeout.
        "timeout": -1.0
    }
]
```

## Using Redis

`execCommandAsync()` executes Redis commands asynchronously.

It takes at least three parameters:

1. Success callback
2. Error callback
3. Redis command

The command can be a C-style format string, followed by format arguments.

### Setting a Value

Set the key `name` to `drogon`:

```cpp
redisClient->execCommandAsync(
    [](const drogon::nosql::RedisResult &r) {},
    [](const std::exception &err) {
        LOG_ERROR << "something failed!!! " << err.what();
    },
    "set name drogon");
```

Or set `myid` to `587d-4709-86e4`:

```cpp
redisClient->execCommandAsync(
    [](const drogon::nosql::RedisResult &r) {},
    [](const std::exception &err) {
        LOG_ERROR << "something failed!!! " << err.what();
    },
    "set myid %s", "587d-4709-86e4");
```

### Retrieving a Value

```cpp
redisClient->execCommandAsync(
    [](const drogon::nosql::RedisResult &r) {
        if (r.type() == RedisResultType::kNil)
            LOG_INFO << "Cannot find variable associated with the key 'name'";
        else
            LOG_INFO << "Name is " << r.asString();
    },
    [](const std::exception &err) {
        LOG_ERROR << "something failed!!! " << err.what();
    },
    "get name");
```

## Transaction

Redis transactions allow multiple commands to be executed in a single step.

All commands within a transaction are executed in order, and no commands from other clients can execute in the middle of the transaction.

Note that a transaction is **not atomic**.

This means:

- After receiving the `EXEC` command, the transaction executes.
- If one command fails, the remaining commands still execute.
- Redis transactions do not support rollback operations.

### Creating a Transaction

The `newTransactionAsync()` method creates a new transaction.

The transaction can then be used like a normal `RedisClient`.

Finally, `RedisTransaction::execute()` executes the transaction.

```cpp
redisClient->newTransactionAsync(
    [](const RedisTransactionPtr &transPtr) {

        transPtr->execCommandAsync(
            [](const drogon::nosql::RedisResult &r) {
                /* this command works */
            },
            [](const std::exception &err) {
                /* this command failed */
            },
            "set name drogon");

        transPtr->execute(
            [](const drogon::nosql::RedisResult &r) {
                /* transaction worked */
            },
            [](const std::exception &err) {
                /* transaction failed */
            });
    });
```

## Coroutines

Redis clients support coroutines.

One should use GCC 11 or newer and enable C++20:

```bash
cmake -DCMAKE_CXX_FLAGS="-std=c++20"
```

See the coroutine section for more information.

Example:

```cpp
try
{
    auto transaction =
        co_await redisClient->newTransactionCoro();

    co_await transaction->execCommandCoro(
        "set zzz 123");

    co_await transaction->execCommandCoro(
        "set mening 42");

    co_await transaction->executeCoro();
}
catch(const std::exception& e)
{
    LOG_ERROR << "Redis failed: " << e.what();
}
```
