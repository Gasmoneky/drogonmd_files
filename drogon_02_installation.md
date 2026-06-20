# Installation

This section takes Ubuntu 24.04, CentOS 7.5, MacOS 12.2 as an example to introduce the installation process. Other systems are similar;

## System Requirements

* The Linux kernel should be not lower than 2.6.9, 64-bit version;
* The gcc version is not less than 5.4.0, suggest to use version 11 or above;
* Use cmake as the build tool, and the cmake version should be not less than 3.5;
* Use git as the version management tool;

## Library Dependencies

### Built-in
* **trantor**, a non-blocking I/O C++ network library, also developed by the author of Drogon, has been used as a git repository submodule, no need to install in advance;

### Mandatory
* **jsoncpp**, JSON's c++ library, the version should be no less than 1.7;
* **libuuid**, generating c library of uuid;
* **zlib**, used to support compressed transmission;

### Optional
* **boost**, the version should be no less than 1.61, is required only if the C++ compiler does not support C++ 17 and if the STL doesn't fully support std::filesystem.
* **OpenSSL**, after installed, drogon will support HTTPS as well, otherwise drogon only supports HTTP.
* **c-ares**, after installed, drogon will be more efficient with DNS;
* **libbrotli**, after installed, drogon will support brotli compression when sending HTTP responses;
* **The client development libraries of postgreSQL, mariadb and sqlite3**, if one or more of them is installed, drogon will support access to the according database.
* **hiredis**, after installed, drogon will support access to redis.
* **gtest**, after installed, the unit tests can be compiled.
* **yaml-cpp**, after installed, drogon will support config file with yaml format.

## System Preparation Examples

### Ubuntu 24.04
* **Environment**
```bash
  sudo apt install git gcc g++ cmake
{ _ble_edit_exec_gexec__save_lastarg "$@"; } 4>&1 5>&2 &>/dev/null
