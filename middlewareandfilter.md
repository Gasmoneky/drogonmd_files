# Middleware and Filter

In the previous `HttpController` example, the `getInfo()` method should verify whether the user is logged in before returning user information.

While this logic can be written directly inside `getInfo()`, login verification is a common requirement that may be needed by many endpoints. Instead of duplicating the same code everywhere, Drogon provides **Middleware** and **Filters**.

Middleware and filters allow developers to separate common logic from business logic and apply it before controller handlers are executed.

---

## Middleware Architecture

Drogon middleware follows the **Onion Model**.

After the framework successfully matches a route:

1. The outermost middleware is executed.
2. The request proceeds through each middleware layer.
3. The final controller handler is executed.
4. The response travels back through the middleware layers in reverse order.

```text
Request
   ↓
+-------------+
| Middleware1 |
+-------------+
       ↓
+-------------+
| Middleware2 |
+-------------+
       ↓
+-------------+
| Controller  |
+-------------+
       ↑
+-------------+
| Middleware2 |
+-------------+
       ↑
+-------------+
| Middleware1 |
+-------------+
       ↑
Response
```

This allows middleware to perform:

- Pre-processing before the request reaches the handler
- Post-processing after the handler returns a response

---

## Request Interception

A middleware may choose to stop request processing.

If a middleware intercepts a request:

- Inner middleware will not execute.
- The controller handler will not execute.
- The response immediately starts returning through the outer middleware layers.

```text
Request
   ↓
Middleware1
   ↓
Middleware2
   ↓
Request Blocked
   ↑
Middleware1
   ↑
Response
```

This is useful for:

- Authentication
- Authorization
- Rate limiting
- IP restrictions
- Security checks

---

## Filters vs Middleware

A filter is essentially a simplified middleware.

### Middleware

Supports:

- Pre-processing
- Post-processing

### Filter

Supports:

- Pre-processing only

No post-processing stage exists.

---

## Built-in Middleware/Filters

Drogon provides several useful filters.

### IntranetIpFilter

```cpp
drogon::IntranetIpFilter
```

Allows requests only from intranet/private network IP addresses.

Otherwise returns:

```text
404 Not Found
```

---

### LocalHostFilter

```cpp
drogon::LocalHostFilter
```

Allows requests only from:

```text
127.0.0.1
::1
```

Otherwise returns:

```text
404 Not Found
```

---

# Custom Middleware

To create custom middleware, inherit from:

```cpp
HttpMiddleware<T>
```

Example:

```cpp
class MyMiddleware
    : public HttpMiddleware<MyMiddleware>
{
public:
    MyMiddleware() {}

    void invoke(
        const HttpRequestPtr &req,
        MiddlewareNextCallback &&nextCb,
        MiddlewareCallback &&mcb) override
    {
        const std::string &origin =
            req->getHeader("origin");

        if(origin.find(
            "www.some-evil-place.com")
            != std::string::npos)
        {
            mcb(
                HttpResponse::
                newNotFoundResponse(req));

            return;
        }

        nextCb(
            [mcb = std::move(mcb)]
            (const HttpResponsePtr &resp)
            {
                resp->addHeader(
                    "Access-Control-Allow-Origin",
                    origin);

                resp->addHeader(
                    "Access-Control-Allow-Credentials",
                    "true");

                mcb(resp);
            });
    }
};
```

---

## Middleware Constructor

Always provide a constructor:

```cpp
MyMiddleware() {}
```

Even if it is empty.

---

## Middleware invoke()

Middleware logic is implemented by overriding:

```cpp
void invoke(
    const HttpRequestPtr &req,
    MiddlewareNextCallback &&nextCb,
    MiddlewareCallback &&mcb
);
```

---

## Middleware Parameters

### req

```cpp
const HttpRequestPtr &req
```

Represents the incoming HTTP request.

---

### nextCb

```cpp
MiddlewareNextCallback
```

Used to pass the request to the next layer of the onion.

Calling:

```cpp
nextCb(...)
```

means:

```text
Continue request processing
```

---

### mcb

```cpp
MiddlewareCallback
```

Used to return control to the outer layer.

Calling:

```cpp
mcb(response);
```

means:

```text
Return response immediately
```

---

## Example Flow

### Request Allowed

```cpp
nextCb(...);
```

Result:

```text
Middleware
   ↓
Next Middleware
   ↓
Controller
```

---

### Request Blocked

```cpp
mcb(response);
```

Result:

```text
Middleware
   ↓
Blocked
   ↑
Response Returned
```

The controller is never executed.

---

# Custom Filters

Filters are lighter than middleware.

To create a filter:

```cpp
class LoginFilter
    : public drogon::HttpFilter<LoginFilter>
{
public:
    void doFilter(
        const HttpRequestPtr &req,
        FilterCallback &&fcb,
        FilterChainCallback &&fccb)
        override;
};
```

You can also generate filters using:

```bash
drogon_ctl create filter LoginFilter
```

---

## Filter Logic

Override:

```cpp
void doFilter(
    const HttpRequestPtr &req,
    FilterCallback &&fcb,
    FilterChainCallback &&fccb
);
```

---

## Filter Parameters

### req

```cpp
const HttpRequestPtr &req
```

Current request.

---

### fcb

```cpp
FilterCallback
```

Used when the request should be rejected.

Signature:

```cpp
void(HttpResponsePtr)
```

Example:

```cpp
fcb(HttpResponse::newNotFoundResponse(req));
```

---

### fccb

```cpp
FilterChainCallback
```

Used when the request is valid.

Signature:

```cpp
void()
```

Example:

```cpp
fccb();
```

This allows Drogon to continue processing.

---

## Login Filter Example

```cpp
void LoginFilter::doFilter(
    const HttpRequestPtr &req,
    FilterCallback &&fcb,
    FilterChainCallback &&fccb)
{
    auto token =
        req->getHeader("token");

    if(token.empty())
    {
        auto resp =
            HttpResponse::
            newHttpResponse();

        resp->setStatusCode(
            k401Unauthorized);

        fcb(resp);
        return;
    }

    fccb();
}
```

Behavior:

```text
Token Exists
    ↓
Continue

Token Missing
    ↓
401 Unauthorized
```

---

# Middleware/Filter Registration

Middleware and filters are registered alongside routes.

The routing macros:

- PATH_ADD
- METHOD_ADD
- WS_PATH_ADD

allow middleware and filter names to be appended.

Example:

```cpp
METHOD_ADD(
    User::getInfo,
    "/{1}/info?token={2}",
    Get,
    "LoginFilter",
    "MyMiddleware"
);
```

---

## Request Requirements

The above route executes only if:

1. The request uses HTTP GET.
2. LoginFilter approves the request.
3. MyMiddleware approves the request.

Only then will:

```cpp
User::getInfo()
```

be executed.

---

## Execution Flow

```text
Request
   ↓
LoginFilter
   ↓
MyMiddleware
   ↓
getInfo()
   ↑
MyMiddleware
   ↑
Response
```

---

# Decoupling

One of Drogon's strengths is loose coupling.

When registering a middleware or filter:

```cpp
METHOD_ADD(
    User::getInfo,
    "/info",
    Get,
    "LoginFilter"
);
```

the controller does **not** need:

```cpp
#include "LoginFilter.h"
```

Controllers and middleware remain completely independent.

---

# Namespace Considerations

If a middleware or filter is declared inside a namespace, the full namespace must be used during registration.

Example:

```cpp
namespace auth
{
class LoginFilter
    : public HttpFilter<LoginFilter>
{
};
}
```

Registration:

```cpp
METHOD_ADD(
    User::getInfo,
    "/info",
    Get,
    "auth::LoginFilter"
);
```

Incorrect:

```cpp
"LoginFilter"
```

Correct:

```cpp
"auth::LoginFilter"
```

---

# Summary

Middleware and filters allow reusable request-processing logic.

## Middleware Features

- Pre-processing
- Post-processing
- Request interception
- Onion model architecture

## Filter Features

- Pre-processing only
- Lightweight implementation
- Easy authentication and validation

## Common Use Cases

- Login verification
- Permission checks
- IP restrictions
- CORS handling
- Rate limiting
- Request validation
- Logging
- Security enforcement

Middleware and filters help keep controller code clean, reusable, and focused on business logic.
