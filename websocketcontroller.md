# Controller - WebSocketController

As the name implies, `WebSocketController` is used to process WebSocket logic.

WebSocket is a persistent HTTP-based communication protocol. During connection setup, the client and server exchange an HTTP request and response. Once the connection is established, all communication occurs through WebSocket messages.

Unlike normal HTTP requests:

- The connection remains open.
- Messages can be sent in either direction at any time.
- Message content is unrestricted.
- Messages are transmitted independently of request-response cycles.

---

## Generating a WebSocketController

Drogon can automatically generate a WebSocket controller using `drogon_ctl`.

Command format:

```bash
drogon_ctl create controller -w <[namespace::]class_name>
```

### Example

Create a simple echo server controller:

```bash
drogon_ctl create controller -w EchoWebsock
```

This generates:

```text
EchoWebsock.h
EchoWebsock.cc
```

---

## Generated Header File

### EchoWebsock.h

```cpp
#pragma once

#include <drogon/WebSocketController.h>

using namespace drogon;

class EchoWebsock
    : public drogon::WebSocketController<EchoWebsock>
{
public:
    void handleNewMessage(
        const WebSocketConnectionPtr&,
        std::string &&,
        const WebSocketMessageType &) override;

    void handleNewConnection(
        const HttpRequestPtr &,
        const WebSocketConnectionPtr&) override;

    void handleConnectionClosed(
        const WebSocketConnectionPtr&) override;

    WS_PATH_LIST_BEGIN

    // List path definitions here

    WS_PATH_LIST_END
};
```

---

## Generated Source File

### EchoWebsock.cc

```cpp
#include "EchoWebsock.h"

void EchoWebsock::handleNewMessage(
    const WebSocketConnectionPtr &wsConnPtr,
    std::string &&message)
{
    // Write your application logic here
}

void EchoWebsock::handleNewConnection(
    const HttpRequestPtr &req,
    const WebSocketConnectionPtr &wsConnPtr)
{
    // Write your application logic here
}

void EchoWebsock::handleConnectionClosed(
    const WebSocketConnectionPtr &wsConnPtr)
{
    // Write your application logic here
}
```

---

# Usage

## Path Mapping

After editing the controller:

### EchoWebsock.h

```cpp
#pragma once

#include <drogon/WebSocketController.h>

using namespace drogon;

class EchoWebsock
    : public drogon::WebSocketController<EchoWebsock>
{
public:
    virtual void handleNewMessage(
        const WebSocketConnectionPtr&,
        std::string &&,
        const WebSocketMessageType &) override;

    virtual void handleNewConnection(
        const HttpRequestPtr &,
        const WebSocketConnectionPtr&) override;

    virtual void handleConnectionClosed(
        const WebSocketConnectionPtr&) override;

    WS_PATH_LIST_BEGIN

    WS_PATH_ADD("/echo");

    WS_PATH_LIST_END
};
```

### EchoWebsock.cc

```cpp
#include "EchoWebsock.h"

void EchoWebsock::handleNewMessage(
    const WebSocketConnectionPtr &wsConnPtr,
    std::string &&message)
{
    wsConnPtr->send(message);
}

void EchoWebsock::handleNewConnection(
    const HttpRequestPtr &req,
    const WebSocketConnectionPtr &wsConnPtr)
{
}

void EchoWebsock::handleConnectionClosed(
    const WebSocketConnectionPtr &wsConnPtr)
{
}
```

---

## Echo Server Example

This controller creates a simple echo service.

Whenever a client sends a message:

```text
Hello Server
```

The server immediately sends back:

```text
Hello Server
```

using:

```cpp
wsConnPtr->send(message);
```

---

# WebSocket Path Registration

WebSocket routes are registered using:

```cpp
WS_PATH_ADD("/echo");
```

This registers the controller at:

```text
ws://localhost/echo
```

or

```text
wss://localhost/echo
```

when HTTPS is enabled.

---

## WebSocket Route Features

The `WS_PATH_ADD()` macro works similarly to:

- `PATH_ADD()`
- `METHOD_ADD()`

It supports:

- Multiple paths
- Filters
- Route constraints

WebSocket routes are managed independently of HTTP routes.

This means:

```text
/echo
```

can exist simultaneously as:

- HttpSimpleController route
- HttpController route
- WebSocketController route

without conflicts.

---

# Virtual Functions

A custom WebSocket controller must implement three virtual functions.

```cpp
virtual void handleNewConnection(
    const HttpRequestPtr &req,
    const WebSocketConnectionPtr &wsConn);

virtual void handleNewMessage(
    const WebSocketConnectionPtr &wsConn,
    std::string &&message,
    const WebSocketMessageType &);

virtual void handleConnectionClosed(
    const WebSocketConnectionPtr &wsConn);
```

---

## handleNewConnection()

Called immediately after the WebSocket connection is established.

```cpp
virtual void handleNewConnection(
    const HttpRequestPtr &req,
    const WebSocketConnectionPtr &wsConn);
```

### Parameters

| Parameter | Description |
|------------|------------|
| `req` | Original HTTP upgrade request |
| `wsConn` | WebSocket connection object |

### Typical Uses

- Validate tokens
- Authenticate users
- Read cookies
- Read headers
- Initialize session data

Example:

```cpp
void EchoWebsock::handleNewConnection(
    const HttpRequestPtr &req,
    const WebSocketConnectionPtr &wsConn)
{
    auto token = req->getParameter("token");

    LOG_INFO << "Client connected with token "
             << token;
}
```

---

## handleNewMessage()

Called whenever a new message is received.

```cpp
virtual void handleNewMessage(
    const WebSocketConnectionPtr &wsConn,
    std::string &&message,
    const WebSocketMessageType &type);
```

### Parameters

| Parameter | Description |
|------------|------------|
| `wsConn` | Current WebSocket connection |
| `message` | Decoded message payload |
| `type` | Message type |

The framework automatically:

- Decodes frames
- Reassembles fragmented packets
- Extracts payloads

You receive the actual message content directly.

Example:

```cpp
void EchoWebsock::handleNewMessage(
    const WebSocketConnectionPtr &wsConn,
    std::string &&message,
    const WebSocketMessageType &)
{
    LOG_INFO << message;

    wsConn->send(message);
}
```

---

## handleConnectionClosed()

Called when the WebSocket connection closes.

```cpp
virtual void handleConnectionClosed(
    const WebSocketConnectionPtr &wsConn);
```

Typical uses:

- Cleanup resources
- Remove sessions
- Update user status
- Save logs

Example:

```cpp
void EchoWebsock::handleConnectionClosed(
    const WebSocketConnectionPtr &wsConn)
{
    LOG_INFO << "Connection closed";
}
```

---

# WebSocketConnection Interface

The `WebSocketConnection` object provides several useful methods.

---

## Sending Messages

Send a string:

```cpp
void send(const std::string &msg);
```

Example:

```cpp
wsConn->send("Hello Client");
```

---

Send raw data:

```cpp
void send(const char *msg,
          uint64_t len);
```

Example:

```cpp
wsConn->send(buffer, length);
```

The framework automatically handles:

- Encoding
- Frame creation
- Packet transmission

---

## Connection Addresses

### Local Address

```cpp
const trantor::InetAddress &
localAddr() const;
```

Returns the server address.

---

### Peer Address

```cpp
const trantor::InetAddress &
peerAddr() const;
```

Returns the client address.

Example:

```cpp
LOG_INFO << wsConn->peerAddr().toIpPort();
```

---

## Connection State

Check whether the connection is active:

```cpp
bool connected() const;
```

Example:

```cpp
if(wsConn->connected())
{
    wsConn->send("Ping");
}
```

---

Check whether the connection is closed:

```cpp
bool disconnected() const;
```

---

## Closing Connections

### Close Write Side

```cpp
void shutdown();
```

---

### Force Close

```cpp
void forceClose();
```

Example:

```cpp
wsConn->forceClose();
```

Immediately terminates the connection.

---

# Connection Context

Each WebSocket connection can store custom data.

---

## Set Context

```cpp
void setContext(const any &context);
```

Example:

```cpp
wsConn->setContext(userId);
```

---

## Get Context

```cpp
const any &getContext() const;
```

Example:

```cpp
auto id =
    any_cast<std::string>(
        wsConn->getContext());
```

---

## Mutable Context

```cpp
any *getMutableContext();
```

Allows modification of stored data.

---

## Typical Context Usage

Store:

- User IDs
- Session information
- Authentication tokens
- Chat room information
- Game state

Example:

```cpp
wsConn->setContext(std::string("user123"));
```

Later:

```cpp
auto user =
    any_cast<std::string>(
        wsConn->getContext());

LOG_INFO << user;
```

---

# Security Considerations

Standard WebSocket connections:

```text
ws://
```

are not encrypted.

Traffic can be intercepted just like ordinary HTTP traffic.

---

## Secure WebSockets

Use HTTPS/TLS:

```text
wss://
```

Benefits:

- Encryption
- Authentication
- Protection against sniffing
- Secure token transmission

Drogon handles TLS internally, so application code remains unchanged.

---

# Summary

`WebSocketController` is Drogon's controller type for WebSocket applications.

Key features:

- Persistent bidirectional communication
- WebSocket route mapping with `WS_PATH_ADD()`
- Connection lifecycle callbacks
- Automatic frame decoding
- Easy message sending
- Per-connection context storage
- Support for filters
- Compatible with secure `wss://` connections

Required virtual functions:

1. `handleNewConnection()`
2. `handleNewMessage()`
3. `handleConnectionClosed()`

Common use cases:

- Real-time chat applications
- Live notifications
- Multiplayer games
- Collaborative editors
- Dashboards
- Streaming systems
```
