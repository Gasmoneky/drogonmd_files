# File Handler

File handling in Drogon is performed using:

- `MultiPartParser`
- `HttpFile`

These classes allow you to:

- Parse multipart/form-data requests
- Extract uploaded files
- Read form fields
- Validate file information
- Save files to disk

---

# Overview

When a browser uploads a file using:

```html
<form enctype="multipart/form-data">
```

the uploaded data arrives as a multipart request.

Drogon provides:

```cpp
MultiPartParser
```

to parse the request and extract:

- Files
- Form fields

---

# MultiPartParser

## Summary

`MultiPartParser` is responsible for:

- Reading multipart/form-data requests
- Extracting uploaded files
- Extracting form parameters
- Storing them temporarily in memory

---

# Creating a Parser

```cpp
MultiPartParser parser;
```

---

# parse()

## Summary

Parses an incoming multipart request.

Must be called before accessing files or form fields.

---

## Syntax

```cpp
int parse(const HttpRequestPtr &req);
```

---

## Parameters

| Parameter | Description |
|------------|------------|
| `req` | Incoming HTTP request |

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
}
```

---

# Complete Upload Flow

```cpp
MultiPartParser parser;

parser.parse(req);

auto files = parser.getFiles();
```

---

# getFiles()

## Summary

Returns all uploaded files.

Must be called after:

```cpp
parse(req);
```

---

## Syntax

```cpp
std::vector<HttpFile> getFiles();
```

---

## Returns

```cpp
std::vector<HttpFile>
```

containing all uploaded files.

---

## Example

```cpp
MultiPartParser parser;

parser.parse(req);

if (parser.getFiles().empty())
{
    std::cout << "No files uploaded";
    return;
}

size_t count =
    parser.getFiles().size();
```

---

## Multiple Files Example

```cpp
for (const auto &file : parser.getFiles())
{
    std::cout
        << file.getFileName()
        << std::endl;
}
```

---

# getParameters()

## Summary

Returns all non-file form fields.

---

## Syntax

```cpp
auto getParameters();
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

HTML Form:

```html
<input name="email">
<input name="username">
<input type="file">
```

---

C++:

```cpp
MultiPartParser parser;

parser.parse(req);

for (const auto &field :
     parser.getParameters())
{
    auto key = field.first;
    auto value = field.second;

    std::cout
        << key
        << " = "
        << value
        << std::endl;
}
```

---

# getParameter<T>()

## Summary

Returns a single form field.

Must be called after:

```cpp
parse(req);
```

---

## Syntax

```cpp
template<typename T>
T getParameter(
    const std::string &key);
```

---

## Parameters

| Parameter | Description |
|------------|------------|
| `key` | Form field name |

---

## Returns

Value converted to type `T`.

If the parameter does not exist:

```cpp
Default Value Of T
```

is returned.

---

# Example

```cpp
MultiPartParser parser;

parser.parse(req);

std::string email =
    parser.getParameter<
        std::string>("email");
```

---

## Validation Example

```cpp
if (email.empty())
{
    std::cout
        << "Email not provided";
}
```

---

## Integer Example

```cpp
int age =
    parser.getParameter<int>("age");
```

---

# HttpFile

## Summary

Represents an uploaded file.

Objects are obtained through:

```cpp
parser.getFiles()
```

---

# Example

```cpp
HttpFile file =
    parser.getFiles()[0];
```

---

# getFileName()

## Summary

Returns the original filename supplied by the client.

---

## Syntax

```cpp
std::string getFileName();
```

---

## Returns

```cpp
std::string
```

---

## Example

```cpp
std::string filename =
    file.getFileName();
```

---

## Example Output

```text
photo.jpg
```

---

# fileLength()

## Summary

Returns the file size.

---

## Syntax

```cpp
size_t fileLength();
```

---

## Returns

```cpp
size_t
```

File size in bytes.

---

## Example

```cpp
size_t size =
    file.fileLength();
```

---

## Example Output

```text
1048576
```

(1 MB)

---

# getFileExtension()

## Summary

Returns the file extension.

---

## Syntax

```cpp
std::string getFileExtension();
```

---

## Returns

```cpp
std::string
```

---

## Example

```cpp
std::string ext =
    file.getFileExtension();
```

---

## Output

```text
jpg
```

or

```text
png
```

or

```text
pdf
```

---

# getMd5()

## Summary

Calculates the MD5 hash of the uploaded file.

Useful for:

- Integrity verification
- Duplicate detection
- File comparison

---

## Syntax

```cpp
std::string getMd5();
```

---

## Example

```cpp
std::string hash =
    file.getMd5();
```

---

## Example Output

```text
d41d8cd98f00b204e9800998ecf8427e
```

---

# save()

## Summary

Saves the uploaded file using its original filename.

---

## Syntax

```cpp
save();
```

---

## Default Save Location

```cpp
drogon::app().getUploadPath()
```

---

## Actual Path

```text
UploadPath/filename
```

---

## Example

```cpp
file.save();
```

---

### Result

```text
uploads/photo.jpg
```

(if UploadPath is configured as `uploads`)

---

# save(path)

## Summary

Saves the file in a specified directory while keeping the original filename.

---

## Syntax

```cpp
save(const std::string &path);
```

---

## Example

### Relative Path

```cpp
file.save("./");
```

Result:

```text
./photo.jpg
```

---

### Absolute Path

```cpp
file.save(
    "/home/user/downloads/");
```

Result:

```text
/home/user/downloads/photo.jpg
```

---

# saveAs()

## Summary

Saves the file using a custom filename.

The original filename is ignored.

---

## Syntax

```cpp
saveAs(
    const std::string &path);
```

---

## Example

```cpp
file.saveAs(
    "./image.png");
```

Result:

```text
./image.png
```

---

## Absolute Path Example

```cpp
file.saveAs(
    "/home/user/uploads/avatar.png");
```

Result:

```text
/home/user/uploads/avatar.png
```

---

# Recommended Usage

Instead of blindly changing extensions:

❌ Bad

```cpp
file.saveAs("./image.png");
```

because the uploaded file may not actually be PNG.

---

✅ Better

```cpp
file.saveAs(
    "./upload."
    + file.getFileExtension());
```

---

# Complete Upload Example

```cpp
#include <drogon/drogon.h>

using namespace drogon;

void uploadHandler(
    const HttpRequestPtr &req,
    std::function<void(
        const HttpResponsePtr &)> &&callback)
{
    MultiPartParser parser;

    parser.parse(req);

    if (parser.getFiles().empty())
    {
        auto resp =
            HttpResponse::newHttpResponse();

        resp->setBody(
            "No file uploaded");

        callback(resp);
        return;
    }

    const HttpFile &file =
        parser.getFiles()[0];

    std::cout
        << "Name: "
        << file.getFileName()
        << std::endl;

    std::cout
        << "Extension: "
        << file.getFileExtension()
        << std::endl;

    std::cout
        << "Size: "
        << file.fileLength()
        << std::endl;

    file.saveAs(
        "./uploads/"
        + file.getFileName());

    auto resp =
        HttpResponse::newHttpResponse();

    resp->setBody(
        "Upload Successful");

    callback(resp);
}
```

---

# Upload Form Example

```html
<form
    action="/upload"
    method="POST"
    enctype="multipart/form-data">

    <input
        type="file"
        name="file">

    <button type="submit">
        Upload
    </button>

</form>
```

---

# File Upload Workflow

```text
Browser
    │
    ▼
Multipart Form
    │
    ▼
HttpRequestPtr
    │
    ▼
MultiPartParser
    │
    ├── getFiles()
    └── getParameters()
    │
    ▼
HttpFile
    │
    ├── getFileName()
    ├── getFileExtension()
    ├── fileLength()
    ├── getMd5()
    ├── save()
    └── saveAs()
    │
    ▼
Stored On Disk
```

---

# Quick Reference

| Class | Method | Description |
|---------|----------|-------------|
| MultiPartParser | `parse()` | Parse multipart request |
| MultiPartParser | `getFiles()` | Get uploaded files |
| MultiPartParser | `getParameters()` | Get form fields |
| MultiPartParser | `getParameter<T>()` | Get single field |
| HttpFile | `getFileName()` | Original filename |
| HttpFile | `fileLength()` | File size |
| HttpFile | `getFileExtension()` | File extension |
| HttpFile | `getMd5()` | MD5 hash |
| HttpFile | `save()` | Save using original name |
| HttpFile | `save(path)` | Save to directory |
| HttpFile | `saveAs(path)` | Save with custom name |
