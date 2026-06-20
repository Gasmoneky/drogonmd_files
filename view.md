# Views Introduction

Although front-end rendering technologies are very popular today, a good web framework should still provide server-side rendering capabilities.

Views allow Drogon applications to dynamically generate HTML pages on the server. The responsibility of a view is presentation only; complex business logic should remain inside controllers.

---

## Background

Early web applications typically generated HTML directly within program code.

Example:

```cpp
std::string html =
    "<html><body>Hello</body></html>";
```

This approach is:

- Difficult to maintain
- Hard to read
- Poorly separated from business logic

Later technologies such as JSP introduced the opposite approach:

```text
HTML + Embedded Code
```

Drogon follows this model using its own template language called:

```text
CSP (C++ Server Pages)
```

---

# Drogon's CSP

Since C++ is a compiled language, CSP files must be converted into C++ source files before compilation.

Drogon provides the `drogon_ctl` tool to automatically perform this conversion.

---

## CSP Tags

Drogon supports several special tags.

---

### Include Tag

```html
<%inc
#include "file.h"
%>
```

Used to include header files.

Example:

```html
<%inc#include "user.h"%>
```

Only `#include` directives should be placed here.

> Most commonly used headers are already included automatically.

---

### C++ Code Block

```html
<%c++
C++ code here
%>
```

Example:

```html
<%c++
std::string name = "Drogon";
%>
```

The enclosed code is copied directly into the generated C++ source file.

---

### @@ (View Data)

```cpp
@@
```

Represents the data object passed from the controller.

Example:

```cpp
auto name =
    @@.get<std::string>("name");
```

Used to retrieve values from `HttpViewData`.

---

### $$ (Output Stream)

```cpp
$$
```

Represents the page output stream.

Example:

```cpp
$$ << "Hello";
```

Outputs:

```html
Hello
```

to the rendered page.

---

### Variable Output

```html
[[ variable ]]
```

Used to output values stored in `HttpViewData`.

Example:

```html
<h1>[[ title ]]</h1>
```

If:

```cpp
data.insert("title", "Welcome");
```

Output:

```html
<h1>Welcome</h1>
```

---

### Supported Types

The `[[ ]]` syntax only supports:

```cpp
const char *
std::string
const std::string
```

Other data types should be output using:

```cpp
$$
```

---

### Expression Output

```html
{% expression %}
```

Outputs the result of a C++ expression.

Example:

```html
<p>{% user.name %}</p>
```

Equivalent to:

```html
<%c++
$$ << user.name;
%>
```

---

### Subviews

```html
<%view Header %>
```

Includes another view.

Example:

```html
<%view Navigation %>
```

Drogon loads the specified subview and inserts it at that location.

Subview nesting is supported.

---

### Layouts

```html
<%layout MainLayout %>
```

Used to inherit from a layout template.

The layout contains a placeholder:

```html
[[]]
```

which indicates where the child view content should be inserted.

Example:

```html
<%layout MainLayout %>
```

Layout file:

```html
<html>
<body>

<header>Site Header</header>

[[]]

<footer>Site Footer</footer>

</body>
</html>
```

The child view content is inserted into the placeholder location.

---

# Using Views

Views are rendered by controllers.

Drogon provides:

```cpp
static HttpResponsePtr
newHttpViewResponse(
    const std::string &viewName,
    const HttpViewData &data
);
```

---

## Parameters

### viewName

```cpp
const std::string &viewName
```

The CSP file name.

Example:

```cpp
"HomePage.csp"
```

or

```cpp
"HomePage"
```

---

### data

```cpp
HttpViewData
```

Contains variables passed from the controller.

Example:

```cpp
HttpViewData data;

data.insert("title", "Home");
data.insert("username", "Ryan");
```

---

# Controller Example

The following handler displays request parameters.

```cpp
drogon::HttpAppFramework::instance()
    .registerHandler(
        "/list_para",
        [=](
            const HttpRequestPtr &req,
            std::function<void(
                const HttpResponsePtr &
            )> &&callback)
        {
            auto para =
                req->getParameters();

            HttpViewData data;

            data.insert(
                "title",
                "ListParameters");

            data.insert(
                "parameters",
                para);

            auto resp =
                HttpResponse::
                newHttpViewResponse(
                    "ListParameters.csp",
                    data);

            callback(resp);
        });
```

---

# Creating a View

Create:

```text
views/ListParameters.csp
```

Contents:

```html
<!DOCTYPE html>
<html>

<%c++
auto para =
@@.get<
std::unordered_map<
std::string,
std::string,
utils::internal::SafeStringHash
>
>("parameters");
%>

<head>
    <meta charset="UTF-8">
    <title>[[ title ]]</title>
</head>

<body>

<%c++ if(para.size()>0){ %>

<h1>Parameters</h1>

<table border="1">

<tr>
    <th>name</th>
    <th>value</th>
</tr>

<%c++ for(auto iter : para){ %>

<tr>
    <td>{%iter.first%}</td>
    <td>
        <%c++
        $$ << iter.second;
        %>
    </td>
</tr>

<%c++ } %>

</table>

<%c++ }else{ %>

<h1>no parameter</h1>

<%c++ } %>

</body>
</html>
```

---

# Generating C++ Source Files

Convert the CSP file:

```bash
drogon_ctl create view ListParameters.csp
```

Generated files:

```text
ListParameters.h
ListParameters.cc
```

These files are compiled into the application.

---

# Testing

Run the application and visit:

```text
http://localhost/list_para?p1=a&p2=b&p3=c
```

Rendered page:

| name | value |
|--------|--------|
| p1 | a |
| p2 | b |
| p3 | c |

---

# Automated CSP Processing

If your project was created with:

```bash
drogon_ctl create project
```

this process is already configured automatically.

Otherwise, you can add CSP compilation to `CMakeLists.txt`.

---

## Locate CSP Files

```cmake
FILE(
    GLOB SCP_LIST
    ${CMAKE_CURRENT_SOURCE_DIR}/views/*.csp
)
```

---

## Generate View Sources

```cmake
foreach(cspFile ${SCP_LIST})

  execute_process(
    COMMAND basename
    ARGS "-s .csp ${cspFile}"
    OUTPUT_VARIABLE classname
  )

  add_custom_command(
    OUTPUT
      ${classname}.h
      ${classname}.cc

    COMMAND
      drogon_ctl

    ARGS
      create view ${cspFile}

    DEPENDS ${cspFile}

    VERBATIM
  )

  set(
    VIEWSRC
    ${VIEWSRC}
    ${classname}.cc
  )

endforeach()
```

---

## Add Generated Sources

```cmake
add_executable(
    webapp
    ${SRC_DIR}
    ${VIEWSRC}
)
```

Now CMake automatically recompiles views whenever CSP files change.

---

# Dynamic View Loading

Drogon can compile and load CSP files at runtime.

Interface:

```cpp
void enableDynamicViewsLoading(
    const std::vector<std::string>
        &libPaths
);
```

---

## Example

```cpp
app().enableDynamicViewsLoading(
{
    "./views"
});
```

---

## How It Works

When enabled:

1. Drogon watches CSP files.
2. Changes are detected automatically.
3. New C++ source files are generated.
4. Shared libraries are compiled.
5. Libraries are loaded dynamically.
6. The application updates without restarting.

---

# Advantages

Dynamic loading allows:

- Live HTML updates
- Faster development
- No application restart
- Rapid UI iteration

---

# Important Notes

### Do Not Mix Static and Dynamic Views

If a view is already compiled into the application:

```text
Static View
```

it cannot be updated dynamically.

Use a separate development directory instead.

---

### Development Use Recommended

Dynamic view loading is best suited for:

```text
Development
Testing
Prototyping
```

---

### Production Recommendation

For production systems:

```text
Compile views directly into the application
```

Benefits:

- Better security
- Better stability
- Faster startup

---

### Symbol Not Found Error

If dynamic view loading fails with:

```text
Symbol not found
```

configure CMake:

```bash
cmake .. -DCMAKE_ENABLE_EXPORTS=on
```

or uncomment:

```cmake
set_property(
    TARGET ${PROJECT_NAME}
    PROPERTY ENABLE_EXPORTS ON
)
```

Then rebuild the project.

---

# Summary

Views provide server-side rendering in Drogon using:

```text
CSP (C++ Server Pages)
```

Key features:

- HTML templates with embedded C++
- Strong separation of presentation and business logic
- Layout support
- Subview support
- Automatic data binding
- Static compilation support
- Dynamic hot-reloading support
- Easy integration with controllers

Views make it possible to generate dynamic HTML pages directly from Drogon applications while keeping code organized and maintainable.
