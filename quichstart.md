# Drogon Quick Start

## Static Site

Let's start with a simple example that introduces the usage of Drogon.

### Create a Project

```bash
drogon_ctl create project your_project_name
```

### Project Structure

```text
├── build
├── CMakeLists.txt
├── config.json
├── controllers
├── filters
├── main.cc
├── models
│   └── model.json
└── views
```

### Build the Project

```bash
cd build
cmake ..
make
```

### Run the Application

```bash
./your_project_name
```

### Create a Static Page

```bash
echo '<h1>Hello Drogon!</h1>' > index.html
```

Visit:

- `http://localhost`
- `http://localhost/index.html`

---

## Port Permission Issues

If you see:

```text
FATAL Permission denied (errno=13),
Bind address failed at 0.0.0.0:80
```

Use a port above 1024:

```cpp
drogon::app().addListener("0.0.0.0", 8080);
```

---

## Supported Static File Types

- html
- js
- css
- xml
- xsl
- txt
- svg
- ttf
- otf
- woff2
- woff
- eot
- png
- jpg
- jpeg
- gif
- bmp
- ico
- icns

# Dynamic Site

## Create a Controller

```bash
drogon_ctl create controller TestCtrl
```

Generated files:

- TestCtrl.h
- TestCtrl.cc

## TestCtrl.h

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
    PATH_ADD("/", Get, Post);
    PATH_ADD("/test", Get);
    PATH_LIST_END
};
```

## TestCtrl.cc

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

## Rebuild

```bash
cd build
cmake ..
make
./your_project_name
```

## Test

Open:

- `http://localhost/`
- `http://localhost/test`

Output:

```text
Hello World!
```

## Notes

- Dynamic routes take precedence over static files.
- No changes to `main.cc` are required when adding controllers.
- Controllers can be stored anywhere included by CMake.
- Using the `controllers/` directory is recommended.
