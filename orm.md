# Database - ORM

## Overview

Drogon provides a built-in **ORM (Object Relational Mapping)** system that allows developers to work with database tables using C++ objects instead of writing SQL manually.

ORM in Drogon consists of two main components:

- **Model Classes** — Represent database tables and rows.
- **Mapper Class** — Performs CRUD (Create, Read, Update, Delete) operations on models.

```text
Database Table
       ↓
   Model Class
       ↓
 Mapper<Model>
       ↓
 Database Operations
```

---

# Model Classes

Before using ORM, model classes must be generated.

Each model class corresponds to:

```text
One Database Table
```

Each model object corresponds to:

```text
One Row in the Table
```

---

## Generating Models

Use:

```bash
drogon_ctl create model <model_path>
```

Example:

```bash
drogon_ctl create model ./models
```

---

# model.json Configuration

The model generator requires a configuration file:

```text
model.json
```

Example:

```json
{
  "rdbms": "postgresql",
  "host": "127.0.0.1",
  "port": 5432,
  "dbname": "test",
  "user": "test",
  "passwd": "",
  "tables": [],
  "relationships": {
    "enabled": false,
    "items": []
  }
}
```

---

## Database Configuration

The following options specify how Drogon connects to the database:

```json
{
  "rdbms": "postgresql",
  "host": "127.0.0.1",
  "port": 5432,
  "dbname": "test",
  "user": "test",
  "passwd": ""
}
```

Supported databases:

- PostgreSQL
- MySQL
- SQLite3

---

## tables Option

```json
"tables": []
```

Controls which tables generate model classes.

### Empty Array

```json
"tables": []
```

Generates models for:

```text
All Tables
```

---

### Specific Tables

```json
"tables": [
  "users",
  "products"
]
```

Generates models only for:

```text
users
products
```

---

# Generated Model Structure

Suppose a table exists:

```sql
users
```

A model class similar to:

```cpp
Users
```

is generated automatically.

---

# Getter Interfaces

Models provide two types of getter methods.

---

## Pointer Getter

Format:

```cpp
getColumnName()
```

Example:

```cpp
user.getUserName();
```

Returns:

```cpp
std::shared_ptr<T>
```

This is useful because database fields may contain:

```sql
NULL
```

---

### Checking NULL Values

```cpp
auto ptr =
    user.getUserName();

if(ptr)
{
    // value exists
}
else
{
    // NULL value
}
```

---

## Value Getter

Format:

```cpp
getValueOfColumnName()
```

Example:

```cpp
user.getValueOfUserName();
```

Returns:

```cpp
const T &
```

for efficiency.

---

### Default Value for NULL

```cpp
user.getValueOfUserName(
    "Unknown"
);
```

If the field is NULL:

```text
Unknown
```

is returned.

---

# Binary Field Getter

For binary database columns:

```sql
blob
bytea
```

Drogon generates:

```cpp
getValueOfColumnNameAsString()
```

Example:

```cpp
user.getValueOfAvatarAsString();
```

Returns binary data as:

```cpp
std::string
```

---

# Setter Interfaces

Setter methods follow:

```cpp
setColumnName(...)
```

Example:

```cpp
user.setUserName("Ryan");
```

---

## Auto-generated Fields

Fields such as:

```sql
AUTO_INCREMENT
SERIAL
IDENTITY
```

typically do not receive setters.

Example:

```sql
id
```

---

# JSON Conversion

Every model provides:

```cpp
toJson()
```

Example:

```cpp
Json::Value json =
    user.toJson();
```

Useful for:

- REST APIs
- Debugging
- Serialization

---

## Binary Data

Binary fields are automatically:

```text
Base64 Encoded
```

inside the generated JSON.

---

# Static Table Metadata

Generated models contain static metadata.

Example:

```cpp
Users::Cols
```

---

## Column Names

```cpp
Users::Cols::_user_id
Users::Cols::_user_name
Users::Cols::_email
```

Advantages:

- Editor autocompletion
- Compile-time checking
- Fewer spelling mistakes

---

# Mapper Class

Database operations are performed through:

```cpp
Mapper<Model>
```

Example:

```cpp
Mapper<Users>
```

---

## Creating a Mapper

```cpp
Mapper<Users> mp(dbClientPtr);
```

The constructor requires:

```cpp
DbClientPtr
```

---

## Transaction Support

Because:

```cpp
Transaction
```

inherits from:

```cpp
DbClient
```

you can also use:

```cpp
Mapper<Users> mp(transactionPtr);
```

allowing ORM operations inside transactions.

---

# Mapper Interfaces

Mapper provides:

## Synchronous

```cpp
findByPrimaryKey()
insert()
update()
deleteBy()
```

Characteristics:

- Blocking
- May throw exceptions

---

## Asynchronous

Characteristics:

- Non-blocking
- Callback-based
- Recommended for production

---

# Exception Handling

Most mapper errors:

```cpp
Database Exceptions
```

are reported through:

```cpp
ExceptionCallback
```

for asynchronous operations.

---

## Important Transaction Note

Exceptions do not always trigger rollback.

Example:

```cpp
findByPrimaryKey()
```

fails to find a row.

or

```cpp
findOne()
```

returns:

```text
0 rows
```

or

```text
More than 1 row
```

---

### UnexpectedRows Exception

In these situations Mapper throws:

```cpp
UnexpectedRows
```

However:

```text
Transaction is NOT automatically rolled back
```

---

### Manual Rollback

You must explicitly call:

```cpp
transaction->rollback();
```

if business logic requires it.

---

# Criteria

Many Mapper methods require:

```cpp
Criteria
```

objects.

Criteria represent:

```text
WHERE Conditions
```

in SQL.

---

## Constructor

```cpp
template <typename T>
Criteria(
    const std::string &colName,
    const CompareOperator &opera,
    T &&arg
);
```

---

## Example

```cpp
Criteria(
    "user_id",
    CompareOperator::EQ,
    1
);
```

Equivalent SQL:

```sql
WHERE user_id = 1
```

---

## Recommended Style

```cpp
Criteria(
    Users::Cols::_user_id,
    CompareOperator::EQ,
    1
);
```

Benefits:

- Auto-completion
- Safer code
- Fewer typos

---

# Comparison Operators

Common operators:

```cpp
EQ
NE
GT
GE
LT
LE
Like
IsNull
IsNotNull
```

---

## Examples

Equal:

```cpp
Criteria(
    Users::Cols::_id,
    CompareOperator::EQ,
    1
);
```

---

Greater Than:

```cpp
Criteria(
    Users::Cols::_age,
    CompareOperator::GT,
    18
);
```

---

NULL Check:

```cpp
Criteria(
    Users::Cols::_avatar,
    CompareOperator::IsNull
);
```

---

# Custom SQL Criteria

For advanced queries:

```cpp
Criteria(
    const CustomSql &sql,
    Arguments &&...args
);
```

---

## Example

```cpp
Criteria(
    CustomSql("tags @> $?"),
    "cloud"
);
```

---

## Recommended Form

```cpp
Criteria(
    "tags @> $?"_sql,
    "cloud"
);
```

Equivalent SQL:

```sql
tags @> 'cloud'
```

---

# Combining Criteria

Criteria supports:

```cpp
&&
||
```

operators.

---

## Example

```cpp
(
 Criteria(
   Users::Cols::_user_name,
   CompareOperator::Like,
   "%Smith"
 )
 &&
 Criteria(
   Users::Cols::_gender,
   CompareOperator::EQ,
   0
 )
)
||
(
 Criteria(
   Users::Cols::_user_name,
   CompareOperator::Like,
   "%Johnson"
 )
 &&
 Criteria(
   Users::Cols::_gender,
   CompareOperator::EQ,
   1
 )
)
```

Equivalent SQL:

```sql
(
 user_name LIKE '%Smith'
 AND gender = 0
)
OR
(
 user_name LIKE '%Johnson'
 AND gender = 1
)
```

Meaning:

```text
Male Smiths
OR
Female Johnsons
```

---

# Mapper Chain Interface

Mapper supports fluent query building.

Example:

```cpp
Mapper<Users> mp(dbClientPtr);

auto users =
    mp.orderBy(
          Users::Cols::_join_time
      )
      .limit(25)
      .offset(0)
      .findAll();
```

---

## Equivalent SQL

```sql
SELECT *
FROM users
ORDER BY join_time
LIMIT 25
OFFSET 0;
```

---

## Common Chain Methods

```cpp
limit()
offset()
orderBy()
groupBy()
having()
```

---

## One-Time Usage

After execution:

```cpp
findAll()
findBy()
findOne()
```

all chain settings are cleared automatically.

---

# Convert Configuration

The `convert` option allows automatic value transformation.

Example:

```json
{
  "convert": {
    "enabled": true,
    "items": []
  }
}
```

---

## Conversion Hooks

### After Database Read

```json
"after_db_read"
```

Executed after reading data.

Signature:

```cpp
void(
  std::shared_ptr<T>&
);
```

---

### Before Database Write

```json
"before_db_write"
```

Executed before writing data.

Signature:

```cpp
void(
  std::shared_ptr<T>&
);
```

---

## Use Cases

- Encryption
- Decryption
- Compression
- Formatting
- Validation

---

# Relationships

Relationships can be defined in:

```json
relationships
```

inside `model.json`.

Unlike many ORMs, Drogon does not automatically infer foreign keys.

Relationships are configured manually.

---

# Relationship Types

Drogon supports:

```text
has one
has many
many to many
```

---

# Has One

Represents:

```text
One-to-One
```

Example:

```text
Product ↔ SKU
```

Configuration:

```json
{
  "type": "has one",
  "original_table_name": "products",
  "target_table_name": "skus",
  "enable_reverse": true
}
```

Generated method:

```cpp
getSKU(...)
```

Reverse:

```cpp
getProduct(...)
```

---

# Has Many

Represents:

```text
One-to-Many
```

Example:

```text
Product → Reviews
```

Configuration:

```json
{
  "type": "has many",
  "original_table_name": "products",
  "target_table_name": "reviews"
}
```

Generated method:

```cpp
getReviews(...)
```

Returns:

```cpp
std::vector<Reviews>
```

Reverse:

```cpp
getProduct(...)
```

---

# Many-to-Many

Represents:

```text
Many ↔ Many
```

Example:

```text
Products ↔ Carts
```

through:

```text
carts_products
```

pivot table.

---

## Configuration

```json
{
  "type": "many to many",
  "original_table_name": "products",
  "target_table_name": "carts",
  "pivot_table": {
    "table_name": "carts_products"
  }
}
```

---

## Generated Method

```cpp
getCarts(...)
```

Returns:

```cpp
std::vector<
  std::pair<
      Carts,
      CartsProducts
  >
>
```

Reverse:

```cpp
getProducts(...)
```

---

# RESTful API Controllers

Drogon can automatically generate REST APIs for tables.

Enable via:

```json
restful_api_controllers
```

inside:

```json
model.json
```

---

## Generated Features

Without writing code, Drogon can generate APIs for:

- Create
- Read
- Update
- Delete

---

## Supported Operations

### Query by Primary Key

```http
GET /users/1
```

---

### Conditional Queries

```http
GET /users?name=Ryan
```

---

### Sorting

```http
GET /users?sort=name
```

---

### Field Selection

```http
GET /users?fields=id,name
```

---

### Aliasing

Hide actual database column names by assigning aliases.

---

# Generated Controller Design

Each generated controller contains:

## Base Class

```text
Auto-generated
Table-dependent
```

---

## Subclass

```text
Custom business logic
Custom API behavior
```

---

## Why This Design?

When the database schema changes:

```bash
drogon_ctl create model
```

can regenerate only the base classes.

Your custom subclass remains untouched.

Enable:

```json
"generate_base_only": true
```

to regenerate only base implementations.

---

# Summary

Drogon's ORM provides:

## Models

- One model per table
- One object per row
- Auto-generated getters and setters
- JSON conversion support

## Mapper

- CRUD operations
- Sync and async interfaces
- Transaction support
- Fluent query builder

## Criteria

- SQL-like conditions
- AND / OR support
- Custom SQL support

## Relationships

- Has One
- Has Many
- Many To Many

## REST API Generation

- Automatic CRUD endpoints
- Querying, filtering, sorting
- Extensible through subclasses

Together, Models, Mapper, Criteria, and Relationships provide a powerful ORM layer that allows developers to work with databases using modern C++ objects rather than raw SQL.
