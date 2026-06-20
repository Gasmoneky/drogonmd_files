# Session

A **Session** is an important concept in web applications. It is used to store client state information on the server side.

Sessions typically work together with browser cookies. Drogon provides built-in session support that allows applications to maintain user-specific data across multiple requests.

By default, session support is **disabled**.

---

# Enabling and Disabling Sessions

Drogon provides the following methods through the `HttpAppFramework` singleton:

```cpp
void disableSession();

void enableSession(
    const size_t timeout = 0,
    Cookie::SameSite sameSite =
        Cookie::SameSite::kNull
);
```

---

## Disable Sessions

```cpp
app().disableSession();
```

Disables all session functionality.

---

## Enable Sessions

```cpp
app().enableSession();
```

Enables session support using default settings.

---

## Custom Timeout

```cpp
app().enableSession(1200);
```

The timeout value is specified in **seconds**.

```text
1200 seconds = 20 minutes
```

If a user does not access the application within the specified timeout period, the session expires automatically.

---

## Infinite Session Lifetime

```cpp
app().enableSession(0);
```

A timeout value of:

```cpp
0
```

means Drogon keeps the session alive for the entire lifetime of the application.

Sessions will only be removed when:

- The application stops
- The session is manually deleted

---

## SameSite Cookie Setting

```cpp
app().enableSession(
    1200,
    Cookie::SameSite::kStrict
);
```

The second parameter controls the:

```text
SameSite
```

attribute of the generated session cookie.

Common values include:

```cpp
Cookie::SameSite::kStrict
Cookie::SameSite::kLax
Cookie::SameSite::kNone
Cookie::SameSite::kNull
```

This affects how browsers send session cookies during cross-site requests.

---

# Cookie Requirement

Sessions depend on browser cookies.

Before enabling sessions, ensure that clients support cookies.

Without cookies:

```text
No SessionID cookie
```

means Drogon cannot identify returning users.

As a result:

```text
Every request creates a new session
```

which can waste:

- Memory
- CPU resources
- Session storage

---

# Session Object

Drogon represents a session using:

```cpp
drogon::Session
```

The session behaves similarly to:

```cpp
HttpViewData
```

It stores key-value pairs and supports arbitrary C++ types.

Features include:

- Store any type of object
- Thread-safe access
- Concurrent reads
- Concurrent writes

---

# Accessing the Session

The framework automatically associates a session with each request.

The session can be obtained through:

```cpp
SessionPtr session() const;
```

from the `HttpRequest` object.

Example:

```cpp
auto session = req->session();
```

---

## Session Pointer Type

```cpp
SessionPtr
```

is a smart pointer to the session object.

Through it, you can:

- Insert values
- Retrieve values
- Modify values
- Remove values
- Check existence

---

# Common Session Operations

---

## Insert Data

```cpp
req->session()->insert(
    "username",
    std::string("Ryan")
);
```

Stores:

```text
username = Ryan
```

---

## Check if a Key Exists

```cpp
if(req->session()->find("username"))
{
    // exists
}
```

Returns:

```cpp
true
```

if the key exists.

---

## Retrieve Data

```cpp
auto username =
    req->session()->get<std::string>(
        "username"
    );
```

---

## Modify Existing Data

```cpp
req->session()->modify<int>(
    "counter",
    [](int &value)
    {
        value++;
    });
```

---

## Remove Data

```cpp
req->session()->erase("username");
```

Deletes the key from the session.

---

# Example: Access Frequency Limiter

Suppose we want to prevent users from accessing a page more than once every 10 seconds.

Logic:

```text
First visit
    ↓
Allow

Second visit within 10 seconds
    ↓
Reject

Second visit after 10 seconds
    ↓
Allow
```

We can implement this using a filter and store the user's last visit time inside the session.

---

# TimeFilter Example

```cpp
#include "TimeFilter.h"
#include <trantor/utils/Date.h>
#include <trantor/utils/Logger.h>

#define VDate "visitDate"

void TimeFilter::doFilter(
    const HttpRequestPtr &req,
    FilterCallback &&cb,
    FilterChainCallback &&ccb)
{
    trantor::Date now =
        trantor::Date::date();

    LOG_TRACE << "";

    if(req->session()->find(VDate))
    {
        auto lastDate =
            req->session()->get<
                trantor::Date
            >(VDate);

        LOG_TRACE
            << "last:"
            << lastDate.toFormattedString(false);

        req->session()->modify<
            trantor::Date>(
            VDate,
            [now](trantor::Date &vdate)
            {
                vdate = now;
            });

        LOG_TRACE
            << "update visitDate";

        if(now > lastDate.after(10))
        {
            // More than 10 seconds later

            ccb();
            return;
        }
        else
        {
            Json::Value json;

            json["result"] = "error";

            json["message"] =
                "Access interval should "
                "be at least 10 seconds";

            auto res =
                HttpResponse::
                newHttpJsonResponse(json);

            cb(res);
            return;
        }
    }

    LOG_TRACE
        << "first access, insert visitDate";

    req->session()->insert(
        VDate,
        now);

    ccb();
}
```

---

# How the Filter Works

### First Visit

No session value exists:

```cpp
req->session()->find(VDate)
```

returns:

```cpp
false
```

The filter stores:

```text
visitDate = current time
```

and allows the request.

---

### Subsequent Visits

The filter retrieves:

```cpp
visitDate
```

from the session.

Then:

```cpp
now > lastDate.after(10)
```

checks whether at least:

```text
10 seconds
```

have passed.

---

### More Than 10 Seconds

```text
Request Allowed
```

The request continues to the handler.

```cpp
ccb();
```

---

### Less Than 10 Seconds

```text
Request Rejected
```

Returns:

```json
{
  "result": "error",
  "message": "Access interval should be at least 10 seconds"
}
```

using:

```cpp
cb(response);
```

---

# Registering the Filter

Attach the filter to a route:

```cpp
drogon::HttpAppFramework::instance()
    .registerHandler(
        "/slow",
        [=](
            const HttpRequestPtr &req,
            std::function<void(
                const HttpResponsePtr &
            )> &&callback)
        {
            Json::Value json;

            json["result"] = "ok";

            auto resp =
                HttpResponse::
                newHttpJsonResponse(json);

            callback(resp);
        },
        {
            Get,
            "TimeFilter"
        });
```

---

## Route Behavior

### First Request

```http
GET /slow
```

Response:

```json
{
  "result": "ok"
}
```

---

### Immediate Second Request

```http
GET /slow
```

Response:

```json
{
  "result": "error",
  "message": "Access interval should be at least 10 seconds"
}
```

---

### Request After 10 Seconds

```http
GET /slow
```

Response:

```json
{
  "result": "ok"
}
```

---

# Enabling Session Support

Before running the application, sessions must be enabled:

```cpp
drogon::HttpAppFramework::instance()
    .enableSession(1200);
```

This creates sessions with:

```text
20-minute timeout
```

---

# Application Startup

Typical setup:

```cpp
int main()
{
    drogon::app()
        .enableSession(1200);

    drogon::app()
        .addListener(
            "0.0.0.0",
            8080);

    drogon::app().run();
}
```

---

# Session Lifecycle

```text
User Visits Site
        ↓
Session Created
        ↓
SessionID Cookie Sent
        ↓
Browser Stores Cookie
        ↓
Future Requests Include Cookie
        ↓
Drogon Retrieves Session
        ↓
User State Restored
```

---

# Common Session Use Cases

Sessions are commonly used for:

### Authentication

```text
User login status
JWT information
OAuth tokens
```

---

### User Preferences

```text
Theme selection
Language selection
Display settings
```

---

### Shopping Carts

```text
Cart items
Checkout progress
Coupon codes
```

---

### Security

```text
Rate limiting
Access tracking
Failed login counters
```

---

### Temporary Data

```text
Wizard forms
Multi-step processes
Verification codes
```

---

# Summary

Drogon sessions provide server-side storage for user-specific data.

Key features:

- Cookie-based session tracking
- Automatic session management
- Configurable expiration timeout
- Thread-safe access
- Storage of arbitrary C++ types
- Easy integration through `HttpRequest`
- Useful for authentication, rate limiting, user preferences, and temporary state

Important methods:

```cpp
app().enableSession();
app().disableSession();

req->session()->insert();
req->session()->get();
req->session()->modify();
req->session()->erase();
req->session()->find();
```

Sessions make it easy to maintain user state across multiple HTTP requests while keeping application logic clean and organized.
