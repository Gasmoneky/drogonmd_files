# Controller - HttpController

## Generation

You can use the `drogon_ctl` command-line tool to quickly generate custom controller class source files based on `HttpController`.

Command format:

```bash
drogon_ctl create controller -h <[namespace::]class_name>
```

### Example

Create a controller class named `User` under the namespace `demo::v1`:

```bash
drogon_ctl create controller -h demo::v1::User
```

After running the command, two files are generated:

```text
demo_v1_User.h
demo_v1_User.cc
```

---

## Generated Header File

### demo_v1_User.h

```cpp
#pragma once

#include <drogon/HttpController.h>

using namespace drogon;

namespace demo
{
namespace v1
{
class User : public drogon::HttpController<User>
{
  public:
    METHOD_LIST_BEGIN

    // METHOD_ADD(User::get, "/{2}/{1}", Get);
    // METHOD_ADD(User::your_method_name,
    //            "/{1}/{2}/list",
    //            Get);

    // ADD_METHOD_TO(User::your_method_name,
    //               "/absolute/path/{1}/{2}/list",
    //               Get);

    METHOD_LIST_END

    // Example handler declarations:
    // void get(const HttpRequestPtr& req,
    //          std::function<void(const HttpResponsePtr &)> &&callback,
    //          int p1,
    //          std::string p2);

    // void your_method_name(
    //          const HttpRequestPtr& req,
    //          std::function<void(const HttpResponsePtr &)> &&callback,
    //          double p1,
    //          int p2) const;
};
}
}
```

---

## Generated Source File

### demo_v1_User.cc

```cpp
#include "demo_v1_User.h"

using namespace demo::v1;

// Add definition of your processing function here
```

---

# Usage

Let's modify the generated files.

## Updated Header File

### demo_v1_User.h

```cpp
#pragma once

#include <drogon/HttpController.h>

using namespace drogon;

namespace demo
{
namespace v1
{
class User : public drogon::HttpController<User>
{
  public:
    METHOD_LIST_BEGIN

    METHOD_ADD(User::login,
               "/token?userId={1}&passwd={2}",
               Post);

    METHOD_ADD(User::getInfo,
               "/{1}/info?token={2}",
               Get);

    METHOD_LIST_END

    void login(
        const HttpRequestPtr &req,
        std::function<void(const HttpResponsePtr &)> &&callback,
        std::string &&userId,
        const std::string &password);

    void getInfo(
        const HttpRequestPtr &req,
        std::function<void(const HttpResponsePtr &)> &&callback,
        std::string userId,
        const std::string &token) const;
};
}
}
```

---

## Updated Source File

### demo_v1_User.cc

```cpp
#include "demo_v1_User.h"

using namespace demo::v1;

void User::login(
    const HttpRequestPtr &req,
    std::function<void(const HttpResponsePtr &)> &&callback,
    std::string &&userId,
    const std::string &password)
{
    LOG_DEBUG << "User " << userId << " login";

    // Authentication logic
    // Database lookup
    // Password verification

    Json::Value ret;
    ret["result"] = "ok";
    ret["token"] = drogon::utils::getUuid();

    auto resp = HttpResponse::newHttpJsonResponse(ret);
    callback(resp);
}

void User::getInfo(
    const HttpRequestPtr &req,
    std::function<void(const HttpResponsePtr &)> &&callback,
    std::string userId,
    const std::string &token) const
{
    LOG_DEBUG << "User " << userId
              << " get his information";

    Json::Value ret;
    ret["result"] = "ok";
    ret["user_name"] = "Jack";
    ret["user_id"] = userId;
    ret["gender"] = 1;

    auto resp = HttpResponse::newHttpJsonResponse(ret);
    callback(resp);
}
```

---

# HttpController vs HttpSimpleController

| Feature | HttpSimpleController | HttpController |
|----------|----------|----------|
| Number of handlers | One | Multiple |
| Route mapping | PATH_ADD | METHOD_ADD |
| Organization | Single endpoint | Grouped endpoints |
| REST API support | Limited | Excellent |

Because an `HttpController` may contain many handlers, Drogon registers the handler functions themselves instead of using virtual function overrides.

---

# Path Mapping

Path mapping is performed using macros.

All route definitions must be placed between:

```cpp
METHOD_LIST_BEGIN
METHOD_LIST_END
```

Two mapping macros are available:

- `METHOD_ADD`
- `ADD_METHOD_TO`

---

## METHOD_ADD

`METHOD_ADD` automatically prefixes routes with:

```text
/namespace/classname
```

For the example above:

```cpp
METHOD_ADD(User::login,
           "/token?userId={1}&passwd={2}",
           Post);
```

becomes:

```text
/demo/v1/user/token
```

Likewise:

```cpp
METHOD_ADD(User::getInfo,
           "/{1}/info?token={2}",
           Get);
```

becomes:

```text
/demo/v1/user/{1}/info
```

Example URLs:

```text
http://localhost/demo/v1/user/token?userId=xxx&passwd=xxx

http://localhost/demo/v1/user/123/info?token=abcd
```

---

## ADD_METHOD_TO

Unlike `METHOD_ADD`, `ADD_METHOD_TO` does not add any prefix.

Example:

```cpp
ADD_METHOD_TO(User::handler,
              "/api/users",
              Get);
```

Result:

```text
/api/users
```

This path is absolute.

---

# Parameter Mapping

Drogon can automatically map URL parameters to handler arguments.

Example:

```cpp
METHOD_ADD(User::getInfo,
           "/{1}/info?token={2}",
           Get);
```

Handler:

```cpp
void getInfo(
    const HttpRequestPtr &req,
    std::function<void(const HttpResponsePtr &)> &&callback,
    std::string userId,
    const std::string &token) const;
```

Mappings:

```text
{1} -> userId
{2} -> token
```

---

## Supported Parameter Types

### Primitive Types

```cpp
int
long
long long
float
double
long double
unsigned long
unsigned long long
```

### Strings

```cpp
std::string
```

### Custom Types

Any type that can be assigned using:

```cpp
stringstream >> value
```

---

# Path Parameter Placeholders

Several placeholder styles are supported.

### Position Based

```text
{}
```

Maps to the next available parameter.

---

### Explicit Position

```text
{1}
{2}
```

Maps to a specific parameter position.

---

### Named Placeholders

```text
{user_id}
{book_id}
```

Names improve readability.

---

### Explicit Position + Name

```text
{1:user_id}
{2:book_id}
```

Recommended style.

---

## Equivalent Examples

The following routes are identical:

```text
/users/{}/books/{}

/users/{}/books/{2}

/users/{user_id}/books/{book_id}

/users/{1:user_id}/books/{2}
```

---

## Case Sensitivity

### Path Matching

Not case-sensitive.

Example:

```text
/Users
/users
/USERS
```

All match.

### Parameter Names

Case-sensitive.

```text
userId
userid
UserId
```

These are different.

---

# RESTful Route Example

The same path may be reused with different HTTP methods.

```cpp
METHOD_LIST_BEGIN

METHOD_ADD(Book::getInfo,
           "/{1}?detail={2}",
           Get);

METHOD_ADD(Book::newBook,
           "/{1}",
           Post);

METHOD_ADD(Book::deleteOne,
           "/{1}",
           Delete);

METHOD_LIST_END
```

Routes:

```text
GET     /book/123
POST    /book/123
DELETE  /book/123
```

Each request invokes a different handler.

---

# Custom Object Mapping

Drogon can automatically convert an `HttpRequest` into a custom object.

Example model:

```cpp
namespace myapp
{
struct User
{
    std::string userName;
    std::string email;
    std::string address;
};
}
```

---

## Specializing fromRequest()

```cpp
namespace drogon
{

template <>
inline myapp::User fromRequest(
    const HttpRequest &req)
{
    auto json = req.getJsonObject();

    myapp::User user;

    if(json)
    {
        user.userName =
            (*json)["name"].asString();

        user.email =
            (*json)["email"].asString();

        user.address =
            (*json)["address"].asString();
    }

    return user;
}

}
```

---

## Using Custom Mapping

```cpp
class UserController
    : public drogon::HttpController<UserController>
{
public:
    METHOD_LIST_BEGIN

    ADD_METHOD_TO(
        UserController::newUser,
        "/users",
        Post);

    METHOD_LIST_END

    void newUser(
        const HttpRequestPtr &req,
        std::function<void(const HttpResponsePtr &)> &&callback,
        myapp::User &&pNewUser) const;
};
```

The framework automatically creates `pNewUser` from the request body.

---

## Omitting HttpRequestPtr

If the request object is not needed:

```cpp
void newUser(
    myapp::User &&pNewUser,
    std::function<void(const HttpResponsePtr &)> &&callback
) const;
```

Drogon will still perform the conversion.

---

# Multiple Path Mapping

Regular expressions can be used outside `{}` placeholders.

```cpp
ADD_METHOD_TO(
    UserController::handler1,
    "/users/.*",
    Post);

ADD_METHOD_TO(
    UserController::handler2,
    "/{name}/[0-9]+",
    Post);
```

Examples:

```text
/users/anything

/john/123
```

---

# Full Regular Expression Mapping

For advanced matching, use:

```cpp
ADD_METHOD_VIA_REGEX(...)
```

### Examples

```cpp
ADD_METHOD_VIA_REGEX(
    UserController::handler1,
    "/users/(.*)",
    Post);

ADD_METHOD_VIA_REGEX(
    UserController::handler2,
    "/.*([0-9]*)",
    Post);

ADD_METHOD_VIA_REGEX(
    UserController::handler3,
    "/(?!data).*",
    Post);
```

---

## Regex Parameter Mapping

Captured groups are automatically mapped to handler parameters.

Example:

```cpp
ADD_METHOD_VIA_REGEX(
    UserController::handler1,
    "/users/(.*)",
    Post);
```

If the request is:

```text
/users/jack
```

Then:

```text
jack
```

is passed as a handler parameter.

---

# Route Conflict Warning

Be careful when multiple handlers match the same path.

### Same Controller

Drogon executes:

```text
The first registered handler
```

### Different Controllers

Behavior is undefined.

To avoid unexpected behavior:

- Avoid overlapping route definitions.
- Keep route patterns specific.
- Test regex routes carefully.

---

# Summary

`HttpController` provides:

- Multiple handlers per controller
- Flexible route mapping
- Automatic parameter conversion
- Query parameter mapping
- Custom object mapping
- RESTful API support
- Regular expression routing
- Namespace-based route organization

It is the preferred controller type for building structured REST APIs and larger web applications.
