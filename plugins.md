# Plugins

Plugins are used to extend Drogon applications with reusable functionality.

A plugin is:

- A singleton (single instance)
- Automatically created by Drogon
- Automatically initialized during application startup
- Automatically destroyed during application shutdown

Plugins are useful for implementing:

- Caching systems
- Authentication services
- Logging systems
- Data dictionaries
- Notification services
- Background tasks
- Custom application services

---

# Overview

When the framework starts:

```cpp
app().run();
```

Drogon:

1. Reads the configuration file
2. Creates plugin instances
3. Resolves dependencies
4. Calls `initAndStart()`
5. Starts the application

---

## Startup Flow

```text
Application Start
        │
        ▼
Read Configuration
        │
        ▼
Create Plugins
        │
        ▼
Resolve Dependencies
        │
        ▼
initAndStart()
        │
        ▼
Application Running
```

---

# Plugin Configuration

Plugins are configured in:

```json
config.json
```

Example:

```json
{
    "plugins": [
        {
            "name": "DataDictionary",
            "dependencies": [],
            "config": {}
        }
    ]
}
```

---

# Plugin Configuration Fields

Each plugin supports three configuration options:

| Option | Description |
|----------|-------------|
| `name` | Plugin class name |
| `dependencies` | Required plugins |
| `config` | Plugin-specific settings |

---

# name

## Purpose

Specifies the plugin class name.

Drogon uses this value to create the plugin instance.

---

## Example

```json
{
    "name": "DataDictionary"
}
```

---

## Namespaces

If the plugin is inside a namespace:

```cpp
namespace plugins
{
    class DataDictionary;
}
```

Use the full name:

```json
{
    "name": "plugins::DataDictionary"
}
```

---

## Disable Plugin

If the `name` field is omitted:

```json
{
}
```

the plugin is not created.

---

# dependencies

## Purpose

Defines which plugins must be initialized first.

---

## Example

```json
{
    "name": "UserService",
    "dependencies": [
        "DatabasePlugin",
        "CachePlugin"
    ]
}
```

---

## Initialization Order

Given:

```text
DatabasePlugin
        ▲
        │
CachePlugin
        ▲
        │
UserService
```

Initialization occurs as:

```text
DatabasePlugin
       ↓
CachePlugin
       ↓
UserService
```

---

## Shutdown Order

Shutdown happens in reverse:

```text
UserService
       ↓
CachePlugin
       ↓
DatabasePlugin
```

---

# Circular Dependencies

Circular dependencies are forbidden.

---

## Invalid Example

```text
Plugin A
    ▲
    │
    ▼
Plugin B
```

or

```text
A → B → C → A
```

---

## Result

Drogon will:

```text
Report Error
        +
Terminate Application
```

during startup.

---

# config

## Purpose

Provides plugin-specific settings.

---

## Example

```json
{
    "name": "DataDictionary",
    "config":
    {
        "refresh_interval": 60,
        "cache_size": 1000
    }
}
```

---

## Accessing Configuration

The configuration object is passed directly into:

```cpp
initAndStart()
```

Example:

```cpp
void initAndStart(
    const Json::Value &config)
{
    int interval =
        config["refresh_interval"]
            .asInt();
}
```

---

# Plugin Definition

All plugins must inherit from:

```cpp
drogon::Plugin<T>
```

where:

```cpp
T
```

is the plugin class itself.

---

## Example

```cpp
class DataDictionary
    : public drogon::Plugin<DataDictionary>
{
public:

    void initAndStart(
        const Json::Value &config)
        override;

    void shutdown()
        override;
};
```

---

# Required Functions

Every plugin must implement:

```cpp
initAndStart()
```

and

```cpp
shutdown()
```

---

# initAndStart()

## Purpose

Called during application startup.

Use it to:

- Read configuration
- Load resources
- Connect services
- Start background tasks

---

## Signature

```cpp
void initAndStart(
    const Json::Value &config)
    override;
```

---

## Example

```cpp
void DataDictionary::initAndStart(
    const Json::Value &config)
{
    LOG_INFO
        << "Plugin started";
}
```

---

# shutdown()

## Purpose

Called when the application exits.

Use it to:

- Release resources
- Stop threads
- Save state
- Close connections

---

## Signature

```cpp
void shutdown()
    override;
```

---

## Example

```cpp
void DataDictionary::shutdown()
{
    LOG_INFO
        << "Plugin stopped";
}
```

---

# Creating Plugins

Drogon can generate plugin source files automatically.

---

## Command

```bash
drogon_ctl create plugin <class_name>
```

---

## Example

```bash
drogon_ctl create plugin DataDictionary
```

---

## Namespace Example

```bash
drogon_ctl create plugin app::DataDictionary
```

---

# Generated Files

Typically:

```text
plugins/
│
├── DataDictionary.h
└── DataDictionary.cc
```

---

# Accessing Plugin Instances

Plugin instances are created and managed by Drogon.

You never manually create plugins.

---

# Method 1 (Recommended)

## Template Version

```cpp
template <typename T>
T *getPlugin();
```

---

## Example

```cpp
auto *plugin =
    app().getPlugin<DataDictionary>();
```

---

## Benefits

- Type-safe
- No casting required
- Compile-time checking

---

# Method 2

## Name-Based Lookup

```cpp
PluginBase *getPlugin(
    const std::string &name);
```

---

## Example

```cpp
auto *plugin =
    app().getPlugin(
        "DataDictionary");
```

---

## Drawback

Requires casting:

```cpp
auto *plugin =
    dynamic_cast<DataDictionary *>(
        app().getPlugin(
            "DataDictionary"));
```

---

# Accessing Plugins Inside Other Plugins

Since plugins are initialized according to dependencies:

```cpp
void UserPlugin::initAndStart(
    const Json::Value &config)
{
    auto *db =
        app().getPlugin<
            DatabasePlugin>();

    // Safe to use
}
```

---

# When to Call getPlugin()

## Recommended

After:

```cpp
app().run();
```

---

## Example

```cpp
int main()
{
    app().run();

    auto *plugin =
        app().getPlugin<
            DataDictionary>();
}
```

---

# Important Note

Calling:

```cpp
getPlugin()
```

before initialization may return:

```text
Uninitialized Plugin
```

which can lead to unexpected behavior.

---

# Plugin Lifecycle

Plugins have nearly the same lifecycle as the application itself.

---

## Lifecycle Diagram

```text
Application Starts
        │
        ▼
Plugin Created
        │
        ▼
initAndStart()
        │
        ▼
Application Running
        │
        ▼
shutdown()
        │
        ▼
Plugin Destroyed
        │
        ▼
Application Exits
```

---

# Why Raw Pointers Are Returned

Normally Drogon returns:

```cpp
Plugin*
```

instead of:

```cpp
std::shared_ptr<Plugin>
```

because:

- Plugin lifetime is managed by Drogon
- Plugins live for the application's lifetime
- Plugins are not destroyed during execution

Therefore:

```cpp
auto *plugin =
    app().getPlugin<MyPlugin>();
```

is completely safe.

---

# Example Plugin

## Header

```cpp
#pragma once

#include <drogon/plugins/Plugin.h>

class DataDictionary
    : public drogon::Plugin<DataDictionary>
{
public:

    void initAndStart(
        const Json::Value &config)
        override;

    void shutdown()
        override;

    std::string getValue(
        const std::string &key);

private:

    std::unordered_map<
        std::string,
        std::string> data_;
};
```

---

## Source

```cpp
#include "DataDictionary.h"

void DataDictionary::initAndStart(
    const Json::Value &config)
{
    data_["site_name"] =
        "My Website";
}

void DataDictionary::shutdown()
{
    data_.clear();
}

std::string DataDictionary::getValue(
    const std::string &key)
{
    return data_[key];
}
```

---

## Usage

```cpp
auto *dict =
    app().getPlugin<
        DataDictionary>();

std::string siteName =
    dict->getValue(
        "site_name");
```

---

# Common Plugin Use Cases

| Plugin Type | Purpose |
|------------|----------|
| Cache Plugin | Store temporary data |
| Authentication Plugin | User authentication |
| Logging Plugin | Centralized logging |
| Email Plugin | Send emails |
| Notification Plugin | Push notifications |
| Data Dictionary Plugin | Shared configuration data |
| Search Plugin | Search indexing |
| Analytics Plugin | Metrics collection |
| Scheduler Plugin | Background jobs |
| Database Plugin | Database abstraction |

---

# Summary

Plugins are Drogon's built-in dependency-managed service system.

Key features:

- Singleton instances
- Automatic creation
- Automatic destruction
- Dependency management
- Configuration support
- Global accessibility

Main interfaces:

```cpp
initAndStart()
shutdown()
getPlugin<T>()
```

Plugin lifecycle:

```text
Created
    ↓
initAndStart()
    ↓
Running
    ↓
shutdown()
    ↓
Destroyed
```

Plugins are ideal for implementing reusable application-wide services that need to remain available for the entire lifetime of the application.
