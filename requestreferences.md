# HttpRequest Reference

The `HttpRequestPtr` object (commonly named `req`) represents an HTTP request received by Drogon.

It contains all information related to the request, including:

- HTTP method
- URL path
- Query parameters
- Request body
- Headers
- Cookies
- JSON payloads
- Uploaded files

---

# isOnSecureConnection()

## Summary

Checks whether the request was made using HTTPS.

---

## Syntax

```cpp
bool isOnSecureConnection();
```

---

## Parameters

None.

---

## Returns

```cpp
bool
```

| Value | Meaning |
|---------|----------|
| `true` | HTTPS connection |
| `false` | HTTP connection |

---

## Example

```cpp
if (req->isOnSecureConnection())
{
    std::cout << "Secure connection";
}
```

---

# getMethod()

## Summary

Returns the HTTP method used for the request.

Useful when a handler accepts multiple request methods.

---

## Syntax

```cpp
HttpMethod getMethod();
```

---

## Returns

```cpp
HttpMethod
```

Possible values include:

```cpp
HttpMethod::Get
HttpMethod::Post
HttpMethod::Put
HttpMethod::Delete
HttpMethod::Patch
HttpMethod::Options
```

---

## Example

```cpp
#include "mycontroller.h"

using namespace drogon;

void mycontroller::anyhandle(
    const HttpRequestPtr &req,
    std::function<void(const HttpResponsePtr &)> &&callback)
{
    if (req->getMethod() == HttpMethod::Get)
    {
        // Handle GET
    }
    else if (req->getMethod() == HttpMethod::Post)
    {
        // Handle POST
    }
}
```

---

# getParameter()

## Summary

Returns the value of a request parameter.

Behavior depends on the request type:

- GET → URL query string
- POST → Form data

---

## Syntax

```cpp
std::string getParameter(const std::string &key);
```

---

## Parameters

| Parameter | Description |
|------------|------------|
| `key` | Parameter name |

---

## Returns

```cpp
std::string
```

Parameter value.

---

# GET Example

URL:

```text
https://mysite.com/user?id=5
```

Code:

```cpp
std::string id = req->getParameter("id");
```

Convert to number:

```cpp
long id = std::strtol(
    req->getParameter("id").c_str(),
    nullptr,
    10);
```

---

# POST Example

```cpp
std::string email =
    req->getParameter("email");

std::string password =
    req->getParameter("password");
```

---

# getPath()

## Alias

```cpp
path()
```

---

## Summary

Returns the URL path of the request.

Useful when working with dynamic routes or regex routes.

---

## Syntax

```cpp
std::string getPath();
```

---

## Returns

```cpp
std::string
```

Request path.

---

## Example

URL:

```text
https://mysite.com/an-path/?id=5
```

Code:

```cpp
std::string path = req->getPath();
```

Result:

```text
/an-path/
```

---

# getBody()

## Alias

```cpp
body()
```

---

## Summary

Returns the request body content.

---

## Syntax

```cpp
std::string getBody();
```

---

## Returns

```cpp
std::string
```

Body content.

---

## Example

```cpp
std::string body = req->getBody();

std::cout << body;
```

---

# getHeader()

## Summary

Returns the value of a specific HTTP header.

---

## Syntax

```cpp
std::string getHeader(const std::string &key);
```

---

## Parameters

| Parameter | Description |
|------------|------------|
| `key` | Header name |

---

## Returns

```cpp
std::string
```

Header value.

---

## Example

```cpp
if (req->getHeader("Host") != "mysite.com")
{
    // Return HTTP 403
}
```

---

# headers()

## Summary

Returns all request headers.

---

## Syntax

```cpp
auto headers();
```

---

## Returns

```cpp
std::unordered_map<
    std::string,
    std::string
>
```

---

## Example

```cpp
for (const auto &header : req->headers())
{
    auto key = header.first;
    auto value = header.second;

    std::cout << key
              << ": "
              << value
              << std::endl;
}
```

---

# getCookie()

## Summary

Returns a cookie value by name.

---

## Syntax

```cpp
std::string getCookie(
    const std::string &key);
```

---

## Parameters

| Parameter | Description |
|------------|------------|
| `key` | Cookie name |

---

## Returns

```cpp
std::string
```

Cookie value.

---

## Example

```cpp
std::string sessionId =
    req->getCookie("session_id");
```

---

# cookies()

## Summary

Returns all request cookies.

---

## Syntax

```cpp
auto cookies();
```

---

## Returns

```cpp
std::unordered_map<
    std::string,
    std::string
>
```

---

## Example

```cpp
for (const auto &cookie : req->cookies())
{
    auto key = cookie.first;
    auto value = cookie.second;

    std::cout << key
              << "="
              << value
              << std::endl;
}
```

---

# getJsonObject()

## Summary

Parses the request body as JSON.

Most commonly used with:

```text
POST
PUT
PATCH
```

requests.

---

## Syntax

```cpp
auto getJsonObject();
```

---

## Returns

```cpp
Json::Value
```

wrapped in a smart pointer.

---

## Example

Request body:

```json
{
  "email": "test@gmail.com"
}
```

Code:

```cpp
auto jsonData =
    *req->getJsonObject();

std::string email =
    jsonData["email"].asString();
```

---

# Complete JSON Example

```cpp
void mycontroller::anyhandle(
    const HttpRequestPtr &req,
    std::function<void(const HttpResponsePtr &)> &&callback)
{
    auto json =
        *req->getJsonObject();

    std::string email =
        json["email"].asString();

    std::string username =
        json["username"].asString();

    int age =
        json["age"].asInt();
}
```

---

# File Upload Handling

Drogon supports multipart form uploads.

---

## Example

```cpp
#include "mycontroller.h"

using namespace drogon;

void mycontroller::postfile(
    const HttpRequestPtr &req,
    std::function<void(
        const HttpResponsePtr &)> &&callback)
{
    MultiPartParser parser;

    parser.parse(req);

    if (parser.getFiles().empty())
    {
        // No files uploaded
        return;
    }

    const HttpFile file =
        parser.getFiles()[0];

    file.saveAs(
        "/tmp/" +
        file.getFileName());
}
```

---

# MultiPartParser

Used to parse uploaded files.

---

## Create Parser

```cpp
MultiPartParser parser;
```

---

## Parse Request

```cpp
parser.parse(req);
```

---

## Retrieve Files

```cpp
auto files =
    parser.getFiles();
```

---

## Access First File

```cpp
const HttpFile file =
    parser.getFiles()[0];
```

---

## File Information

### File Name

```cpp
file.getFileName();
```

### Save File

```cpp
file.saveAs(
    "/tmp/file.txt");
```

---

# Common HttpRequest Methods Summary

| Method | Purpose |
|----------|----------|
| `isOnSecureConnection()` | Check if request uses HTTPS |
| `getMethod()` | Get HTTP method |
| `getParameter()` | Get query/form parameter |
| `getPath()` | Get request path |
| `getBody()` | Get request body |
| `getHeader()` | Get specific header |
| `headers()` | Get all headers |
| `getCookie()` | Get specific cookie |
| `cookies()` | Get all cookies |
| `getJsonObject()` | Parse JSON body |
| `session()` | Access session object |
| `peerAddr()` | Get client IP address |
| `localAddr()` | Get server address |

---

# Typical Request Processing Flow

```text
Incoming Request
        │
        ▼
HttpRequestPtr req
        │
        ├── getMethod()
        ├── getPath()
        ├── getParameter()
        ├── getHeader()
        ├── getCookie()
        ├── getJsonObject()
        ├── session()
        └── getBody()
        │
        ▼
Business Logic
        │
        ▼
HttpResponse
        │
        ▼
callback(response)
        │
        ▼
Response Sent
```
