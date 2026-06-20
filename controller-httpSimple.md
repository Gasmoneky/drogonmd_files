# Controller - HttpSimpleController

`HttpSimpleController` is the simplest controller type provided by Drogon. It is designed for handling requests with a single handler function.

Drogon provides a command-line tool that can automatically generate a controller class based on `HttpSimpleController`.

---

## Creating a Controller

Use the following command:

```bash
drogon_ctl create controller <[namespace::]class_name>
```

### Example

Create a controller named `TestCtrl`:

```bash
drogon_ctl create controller TestCtrl
```

After running the command, Drogon generates two files:

```text
TestCtrl.h
TestCtrl.cc
```

---

## Generated Header File

### TestCtrl.h

```cpp
#pragma once

#include <drogon/HttpSimpleController.h>

using namespace drogon;

class TestCtrl : public drogon::HttpSimpleController<TestCtrl>
{
public:
    virtual void asyncHandleHttpRequest(
        const HttpRequestPtr &req,
        std::function<void(const HttpResponsePtr &)> &&callback
    ) override;

    PATH_LIST_BEGIN

    // List path definitions here
    // PATH_ADD("/path","filter1","filter2",HttpMethod1,HttpMethod2...);

    PATH_LIST_END
};
```

---

## Generated Source File

### TestCtrl.cc

```cpp
#include "TestCtrl.h"

void TestCtrl::asyncHandleHttpRequest(
    const HttpRequestPtr &req,
    std::function<void(const HttpResponsePtr &)> &&callback)
{
    // Write your application logic here
}
```

---

## Handler Function

Each `HttpSimpleController` can define only one HTTP request handler.

The handler is implemented by overriding the virtual function:

```cpp
virtual void asyncHandleHttpRequest(
    const HttpRequestPtr &req,
    std::function<void(const HttpResponsePtr &)> &&callback
) override;
```

### Parameters

| Parameter | Description |
|-----------|-------------|
| `req` | HTTP request object |
| `callback` | Function used to send the response back to the client |

Because the interface is asynchronous, the callback can be invoked immediately or after a long-running operation completes.

---

## URL Routing

Routing maps URL paths to controller handlers.

For `HttpSimpleController`, routing is configured using macros.

All route definitions must be placed between:

```cpp
PATH_LIST_BEGIN
PATH_LIST_END
```

Routes are registered using the `PATH_ADD` macro.

### Basic Route Example

```cpp
PATH_LIST_BEGIN

PATH_ADD("/");

PATH_LIST_END
```

This maps:

```text
/
```

to the controller handler.

---

## Multiple Route Mappings

A single controller can be mapped to multiple URLs.

Example:

```cpp
PATH_LIST_BEGIN

PATH_ADD("/");
PATH_ADD("/home");
PATH_ADD("/index");

PATH_LIST_END
```

All three URLs invoke the same handler function.

---

## Route Constraints

Additional parameters passed to `PATH_ADD()` act as constraints.

Drogon currently supports two types of constraints:

1. HTTP methods
2. Filters

### HTTP Method Constraints

Example:

```cpp
PATH_ADD("/users", Get);
```

Only GET requests are accepted.

### Multiple Methods

```cpp
PATH_ADD("/users", Get, Post);
```

Allowed methods:

- GET
- POST

### Filter Constraints

Example:

```cpp
PATH_ADD("/admin", "LoginFilter");
```

Before the request reaches the controller, Drogon executes the specified filter.

Filters are commonly used for:

- Authentication
- Authorization
- Rate limiting
- Request validation

### Combining Methods and Filters

```cpp
PATH_ADD("/admin",
         "LoginFilter",
         Get,
         Post);
```

This route:

- Requires the `LoginFilter`
- Allows GET requests
- Allows POST requests

The order of constraints does not matter.

```cpp
PATH_ADD("/admin",
         Get,
         Post,
         "LoginFilter");
```

Produces the same result.

---

## Route Registration Flexibility

Drogon allows:

### One Controller → Multiple Routes

```cpp
PATH_ADD("/");
PATH_ADD("/home");
PATH_ADD("/index");
```

### Multiple Controllers → Same Route

Provided they use different HTTP methods.

Example:

```text
GET  /users  -> Controller A
POST /users  -> Controller B
```

---

## Returning Responses

The handler typically creates an `HttpResponse` object and returns it using the callback.

Example:

```cpp
auto resp = HttpResponse::newHttpResponse();

resp->setStatusCode(k200OK);
resp->setContentTypeCode(CT_TEXT_HTML);
resp->setBody("Your Page Contents");

callback(resp);
```

### Explanation

```cpp
resp->setStatusCode(k200OK);
```

Sets the HTTP status code to:

```text
200 OK
```

```cpp
resp->setContentTypeCode(CT_TEXT_HTML);
```

Sets the content type to:

```text
text/html
```

```cpp
resp->setBody("Your Page Contents");
```

Defines the response body sent to the client.

```cpp
callback(resp);
```

Returns the response to Drogon so it can be transmitted to the browser.

---

## Example Controller

```cpp
#pragma once

#include <drogon/HttpSimpleController.h>

using namespace drogon;

class TestCtrl : public HttpSimpleController<TestCtrl>
{
public:
    virtual void asyncHandleHttpRequest(
        const HttpRequestPtr &req,
        std::function<void(const HttpResponsePtr &)> &&callback
    ) override;

    PATH_LIST_BEGIN

    PATH_ADD("/", Get);
    PATH_ADD("/test", Get);

    PATH_LIST_END
};
```

### Implementation

```cpp
#include "TestCtrl.h"

void TestCtrl::asyncHandleHttpRequest(
    const HttpRequestPtr &req,
    std::function<void(const HttpResponsePtr &)> &&callback)
{
    auto resp = HttpResponse::newHttpResponse();

    resp->setStatusCode(k200OK);
    resp->setContentTypeCode(CT_TEXT_HTML);
    resp->setBody("Hello World!");

    callback(resp);
}
```

---

## Compile-Time Mapping

The `PATH_ADD()` macro performs route registration at compile time.

Benefits include:

- Faster route lookup
- Better optimization
- No runtime route parsing overhead

---

## Runtime Mapping

Drogon also supports runtime route registration.

With runtime mapping:

- Routes can be configured dynamically.
- Mappings can be loaded from configuration files.
- Routes can be modified through custom interfaces.

This allows route changes without recompiling the application.

### Important Restriction

For performance reasons, Drogon does not allow new routes to be added after:

```cpp
app().run();
```

has been called.

All controller mappings must be completed before the application starts serving requests.

---

## Summary

`HttpSimpleController` is the simplest Drogon controller type.

### Features

- One handler per controller
- Easy route registration with `PATH_ADD()`
- Supports multiple route mappings
- Supports HTTP method constraints
- Supports filter constraints
- Asynchronous request processing
- Compile-time route registration for high performance
- Optional runtime route configuration before application startup

It is ideal for simple endpoints and lightweight request handling.
