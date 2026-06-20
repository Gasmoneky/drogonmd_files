# Controller - Introduction

The controller is one of the most important components in web application development.

Controllers are responsible for:

- Defining URLs (routes)
- Specifying allowed HTTP methods
- Applying filters
- Processing requests
- Generating responses

Drogon handles:

- Network communication
- HTTP protocol parsing
- Connection management
- Thread scheduling

This allows developers to focus entirely on application logic.

---

## Controller Handler Interface

Each controller object can contain one or more processing functions (handlers).

A typical handler signature looks like this:

```cpp
void handlerName(
    const HttpRequestPtr &req,
    std::function<void(const HttpResponsePtr &)> &&callback,
    ...
);
```

### Parameters

| Parameter | Description |
|------------|------------|
| `req` | HTTP request object wrapped in a smart pointer |
| `callback` | Callback function used to return the response |
| `...` | Additional parameters automatically mapped from the request |

---

## How Request Processing Works

1. A client sends an HTTP request.
2. Drogon parses the request.
3. Drogon routes the request to the appropriate controller handler.
4. The handler processes the request.
5. The handler creates an `HttpResponse` object.
6. The response is passed to Drogon through the callback.
7. Drogon sends the response back to the client.

Example:

```cpp
auto resp = HttpResponse::newHttpResponse();
resp->setBody("Hello World!");
callback(resp);
```

---

## Automatic Parameter Mapping

Drogon automatically maps URL and request parameters to handler parameters according to predefined mapping rules.

This greatly simplifies application development because developers do not need to manually parse request parameters.

For example:

```cpp
void getUser(
    const HttpRequestPtr &req,
    std::function<void(const HttpResponsePtr &)> &&callback,
    int userId
);
```

If the route contains a user ID, Drogon can automatically populate the `userId` parameter.

---

## Asynchronous Processing

The controller interface is asynchronous.

This means a handler can perform long-running tasks in another thread and invoke the callback only after the task has completed.

```cpp
void handler(
    const HttpRequestPtr &req,
    std::function<void(const HttpResponsePtr &)> &&callback)
{
    // Perform work asynchronously

    auto resp = HttpResponse::newHttpResponse();
    callback(resp);
}
```

This design improves scalability and responsiveness.

---

# Types of Controllers

Drogon provides three controller types:

| Controller Type | Purpose |
|---------------|---------|
| `HttpSimpleController` | Simple route handling |
| `HttpController` | Multiple handlers in a single controller |
| `WebSocketController` | WebSocket communication |

---

## HttpSimpleController Example

A custom controller named `MyClass` can be declared as follows:

```cpp
class MyClass : public drogon::HttpSimpleController<MyClass>
{
public:
    virtual void asyncHandleHttpRequest(
        const HttpRequestPtr &req,
        std::function<void(const HttpResponsePtr &)> &&callback
    ) override;

    PATH_LIST_BEGIN
    PATH_ADD("/json");
    PATH_LIST_END
};
```

### Explanation

- The controller inherits from `HttpSimpleController<MyClass>`.
- `asyncHandleHttpRequest()` handles incoming requests.
- `PATH_ADD("/json")` maps the URL `/json` to this controller.

---

# Controller Life Cycle

Controllers registered with Drogon follow a singleton-like life cycle.

## Important Characteristics

- Only one instance of a controller is created.
- The controller remains alive for the entire application lifetime.
- Controllers are not destroyed while the application is running.

Because of this, member variables can be stored inside controller classes.

Example:

```cpp
class MyController : public drogon::HttpSimpleController<MyController>
{
private:
    int counter = 0;

public:
    // Handler methods
};
```

---

## Thread Safety

Controller handlers execute in a multithreaded environment when Drogon is configured with more than one I/O thread.

Therefore:

- Local variables are generally safe.
- Shared member variables must be protected.

Example:

```cpp
class MyController : public drogon::HttpSimpleController<MyController>
{
private:
    std::mutex mutex_;
    int counter = 0;

public:
    void increaseCounter()
    {
        std::lock_guard<std::mutex> lock(mutex_);
        ++counter;
    }
};
```

> **Warning:** Always protect shared data accessed by multiple threads to avoid race conditions and undefined behavior.

---

## Summary

Controllers in Drogon:

- Define application routes
- Process HTTP requests
- Generate responses
- Support asynchronous execution
- Automatically map request parameters
- Remain alive for the entire application lifetime
- Must be designed with thread safety in mind when using multiple I/O threads

Drogon provides three controller types:

1. `HttpSimpleController`
2. `HttpController`
3. `WebSocketController`

These controllers form the core of request handling in a Drogon web application.
