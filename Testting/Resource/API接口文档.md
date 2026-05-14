# 用户管理 API 接口文档

> 文档版本：v1.0 | 更新日期：2026-05-13

---

## 目录

1. [概述](#概述)
2. [通用信息](#通用信息)
3. [数据模型](#数据模型)
4. [API 端点](#api-端点)
   - [4.1 健康检查](#41-健康检查)
   - [4.2 获取用户列表](#42-获取用户列表)
   - [4.3 获取单个用户](#43-获取单个用户)
   - [4.4 创建用户](#44-创建用户)
   - [4.5 完整更新用户](#45-完整更新用户)
   - [4.6 部分更新用户](#46-部分更新用户)
   - [4.7 删除用户](#47-删除用户)
   - [4.8 批量创建用户](#48-批量创建用户)
   - [4.9 用户统计](#49-用户统计)
5. [错误码说明](#5-错误码说明)
6. [状态码速查](#6-状态码速查)

---

## 概述

本 API 提供完整的用户管理功能，包括用户增删改查、分页搜索、角色过滤、批量操作和数据统计。

**基础路径：** `http://localhost:3000`

**认证方式：** 无（开发版本）

---

## 通用信息

### 请求头

| 头字段 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `Content-Type` | string | 是 | 固定为 `application/json` |
| `Accept` | string | 否 | 固定为 `application/json` |

### 通用响应格式

**成功响应：** 直接返回 JSON 对象或数组。

**错误响应：**

| 字段 | 类型 | 说明 |
|------|------|------|
| `error` | string | 错误描述信息 |
| `code` | string | 错误代码（详见错误码表） |
| `details` | string[] | 验证失败时的详细错误列表（可选） |

**示例：**
```json
{
  "error": "用户不存在",
  "code": "USER_NOT_FOUND"
}
```

---

## 数据模型

### User（用户对象）

| 字段 | 类型 | 必填 | 说明 | 示例 |
|------|------|------|------|------|
| `id` | string | 是 | 用户唯一标识 | `"1"` |
| `name` | string | 是 | 用户名 | `"Admin User"` |
| `email` | string | 是 | 邮箱地址（email 格式） | `"admin@example.com"` |
| `role` | string | 是 | 用户角色：`admin` / `user` / `guest` | `"admin"` |
| `createdAt` | string | 是 | 创建时间（ISO 8601） | `"2026-05-13T08:31:29.685Z"` |
| `updatedAt` | string | 否 | 最后更新时间（ISO 8601，可为 null） | `"2026-05-13T08:32:19.776Z"` |

### CreateUserRequest（创建用户请求）

| 字段 | 类型 | 必填 | 说明 | 示例 |
|------|------|------|------|------|
| `name` | string | 是 | 用户名，至少 2 个字符 | `"张三"` |
| `email` | string | 是 | 邮箱地址，需符合 email 格式 | `"zhangsan@example.com"` |
| `role` | string | 否 | 用户角色，默认 `user` | `"user"` |

### UpdateUserRequest（更新用户请求）

| 字段 | 类型 | 必填 | 说明 | 示例 |
|------|------|------|------|------|
| `name` | string | 否 | 用户名，至少 2 个字符 | `"新名字"` |
| `email` | string | 否 | 邮箱地址 | `"newemail@example.com"` |
| `role` | string | 否 | 用户角色 | `"admin"` |

### PaginationInfo（分页信息）

| 字段 | 类型 | 说明 | 示例 |
|------|------|------|------|
| `page` | integer | 当前页码 | `1` |
| `limit` | integer | 每页数量 | `10` |
| `total` | integer | 总记录数 | `42` |
| `totalPages` | integer | 总页数 | `5` |

### ApiError（标准错误响应）

| 字段 | 类型 | 说明 | 示例 |
|------|------|------|------|
| `error` | string | 错误描述 | `"邮箱已被使用"` |
| `code` | string | 错误代码 | `"EMAIL_EXISTS"` |
| `details` | string[] | 验证失败的详细信息（可选） | `["email 格式无效"]` |

### HealthResponse（健康检查响应）

| 字段 | 类型 | 说明 | 示例 |
|------|------|------|------|
| `status` | string | 服务状态 | `"ok"` |
| `timestamp` | string | 当前时间（ISO 8601） | `"2026-05-13T08:31:45.904Z"` |
| `totalUsers` | integer | 用户总数 | `3` |

### StatsResponse（用户统计响应）

| 字段 | 类型 | 说明 | 示例 |
|------|------|------|------|
| `total` | integer | 用户总数 | `3` |
| `byRole.admin` | integer | 管理员数量 | `1` |
| `byRole.user` | integer | 普通用户数量 | `2` |
| `byRole.guest` | integer | 访客数量 | `0` |

### BatchCreateRequest（批量创建请求）

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `users` | CreateUserRequest[] | 是 | 用户列表，单次最多 100 个 |

### BatchCreateResponse（批量创建响应）

| 字段 | 类型 | 说明 |
|------|------|------|
| `created` | User[] | 成功创建的用户列表 |
| `errors` | object[] | 创建失败的记录列表 |
| `errors[].index` | integer | 失败的用户在请求数组中的索引 |
| `errors[].errors` | string[] | 失败原因列表 |

---

## API 端点

### 4.1 健康检查

检查 API 服务是否正常运行。

**请求**

| 方法 | 路径 |
|------|------|
| `GET` | `/health` |

**参数**

无

**响应**

| 状态码 | 说明 |
|--------|------|
| `200` | 服务正常 |

**响应体结构：**

| 字段 | 类型 | 说明 | 示例 |
|------|------|------|------|
| `status` | string | 服务状态 | `"ok"` |
| `timestamp` | string | 当前时间 | `"2026-05-13T08:31:45.904Z"` |
| `totalUsers` | integer | 用户总数 | `3` |

**调用示例：**
```bash
curl http://localhost:3000/health
```

**响应示例：**
```json
{
  "status": "ok",
  "timestamp": "2026-05-13T08:31:45.904Z",
  "totalUsers": 3
}
```

---

### 4.2 获取用户列表

分页获取用户列表，支持搜索和角色过滤。

**请求**

| 方法 | 路径 |
|------|------|
| `GET` | `/api/users` |

**查询参数**

| 参数名 | 类型 | 必填 | 默认值 | 说明 | 示例 |
|--------|------|------|--------|------|------|
| `page` | integer | 否 | `1` | 页码，最小值 1 | `2` |
| `limit` | integer | 否 | `10` | 每页数量，最小值 1，最大值 100 | `20` |
| `search` | string | 否 | - | 搜索关键词，匹配用户名和邮箱 | `"admin"` |
| `role` | string | 否 | - | 按角色过滤，可选 `admin` / `user` / `guest` | `"admin"` |

**响应**

| 状态码 | 说明 |
|--------|------|
| `200` | 成功返回用户列表（含分页信息） |

**响应体结构：**

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | User[] | 用户列表 |
| `pagination` | PaginationInfo | 分页信息 |

**调用示例：**
```bash
# 获取第一页，每页 10 条
curl "http://localhost:3000/api/users"

# 自定义分页
curl "http://localhost:3000/api/users?page=2&limit=5"

# 搜索
curl "http://localhost:3000/api/users?search=admin"

# 按角色过滤
curl "http://localhost:3000/api/users?role=admin"
```

**响应示例：**
```json
{
  "data": [
    {
      "id": "1",
      "name": "Admin User",
      "email": "admin@example.com",
      "role": "admin",
      "createdAt": "2026-05-13T08:31:29.685Z",
      "updatedAt": null
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 10,
    "total": 1,
    "totalPages": 1
  }
}
```

---

### 4.3 获取单个用户

根据用户 ID 获取用户详细信息。

**请求**

| 方法 | 路径 |
|------|------|
| `GET` | `/api/users/{id}` |

**路径参数**

| 参数名 | 类型 | 必填 | 说明 | 示例 |
|--------|------|------|------|------|
| `id` | string | 是 | 用户唯一标识 | `"1"` |

**响应**

| 状态码 | 说明 |
|--------|------|
| `200` | 成功返回用户详情 |
| `404` | 用户不存在 |

**调用示例：**
```bash
curl http://localhost:3000/api/users/1
```

**成功响应示例：**
```json
{
  "id": "1",
  "name": "Admin User",
  "email": "admin@example.com",
  "role": "admin",
  "createdAt": "2026-05-13T08:31:29.685Z",
  "updatedAt": null
}
```

**错误响应示例：**
```json
{
  "error": "用户不存在",
  "code": "USER_NOT_FOUND"
}
```

---

### 4.4 创建用户

创建一个新用户。

**请求**

| 方法 | 路径 |
|------|------|
| `POST` | `/api/users` |

**请求体参数**

| 字段 | 类型 | 必填 | 说明 | 示例 |
|------|------|------|------|------|
| `name` | string | 是 | 用户名，至少 2 个字符 | `"张三"` |
| `email` | string | 是 | 邮箱地址，需符合 email 格式 | `"zhangsan@example.com"` |
| `role` | string | 否 | 用户角色，默认 `user` | `"user"` |

**响应**

| 状态码 | 说明 |
|--------|------|
| `201` | 用户创建成功 |
| `400` | 请求数据验证失败 |
| `409` | 邮箱已被使用 |

**调用示例：**
```bash
curl -X POST http://localhost:3000/api/users \
  -H "Content-Type: application/json" \
  -d '{"name": "张三", "email": "zhangsan@example.com", "role": "user"}'
```

**成功响应示例（201）：**
```json
{
  "id": "4",
  "name": "张三",
  "email": "zhangsan@example.com",
  "role": "user",
  "createdAt": "2026-05-13T08:32:01.425Z",
  "updatedAt": null
}
```

**验证失败响应示例（400）：**
```json
{
  "error": "验证失败",
  "code": "VALIDATION_ERROR",
  "details": ["email 格式无效"]
}
```

**邮箱重复响应示例（409）：**
```json
{
  "error": "邮箱已被使用",
  "code": "EMAIL_EXISTS"
}
```

---

### 4.5 完整更新用户

完整替换用户信息（PUT —— 所有字段都会被替换，缺失字段视 API 实现处理）。

**请求**

| 方法 | 路径 |
|------|------|
| `PUT` | `/api/users/{id}` |

**路径参数**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `id` | string | 是 | 用户 ID |

**请求体参数**

| 字段 | 类型 | 必填 | 说明 | 示例 |
|------|------|------|------|------|
| `name` | string | 否 | 用户名，至少 2 个字符 | `"张三新版"` |
| `email` | string | 否 | 邮箱地址 | `"zhangsan_new@example.com"` |
| `role` | string | 否 | 用户角色 | `"admin"` |

**响应**

| 状态码 | 说明 |
|--------|------|
| `200` | 更新成功 |
| `404` | 用户不存在 |

**调用示例：**
```bash
curl -X PUT http://localhost:3000/api/users/1 \
  -H "Content-Type: application/json" \
  -d '{"name": "Admin Updated", "email": "admin_new@example.com", "role": "admin"}'
```

---

### 4.6 部分更新用户

仅更新用户的部分字段（PATCH —— 只提供需要修改的字段）。

**请求**

| 方法 | 路径 |
|------|------|
| `PATCH` | `/api/users/{id}` |

**路径参数**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `id` | string | 是 | 用户 ID |

**请求体参数**

| 字段 | 类型 | 必填 | 说明 | 示例 |
|------|------|------|------|------|
| `name` | string | 否 | 用户名（仅想更新时提供） | `"新名字"` |
| `email` | string | 否 | 邮箱地址（仅想更新时提供） | `"newemail@example.com"` |
| `role` | string | 否 | 用户角色（仅想更新时提供） | `"admin"` |

**响应**

| 状态码 | 说明 |
|--------|------|
| `200` | 更新成功 |
| `404` | 用户不存在 |

**调用示例：**
```bash
# 只更新用户名
curl -X PATCH http://localhost:3000/api/users/1 \
  -H "Content-Type: application/json" \
  -d '{"name": "新名字"}'

# 只更新角色
curl -X PATCH http://localhost:3000/api/users/1 \
  -H "Content-Type: application/json" \
  -d '{"role": "admin"}'
```

**响应示例：**
```json
{
  "id": "2",
  "name": "Alice Wang",
  "email": "alice@example.com",
  "role": "user",
  "createdAt": "2026-05-13T08:31:29.686Z",
  "updatedAt": "2026-05-13T08:32:19.776Z"
}
```

---

### 4.7 删除用户

根据用户 ID 删除用户。

**请求**

| 方法 | 路径 |
|------|------|
| `DELETE` | `/api/users/{id}` |

**路径参数**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `id` | string | 是 | 用户 ID |

**响应**

| 状态码 | 说明 |
|--------|------|
| `204` | 删除成功（无响应体） |
| `404` | 用户不存在 |

**调用示例：**
```bash
# 删除用户
curl -X DELETE http://localhost:3000/api/users/4

# 验证已删除（不应返回详情）
curl -X GET http://localhost:3000/api/users/4
# 预期: 404
```

---

### 4.8 批量创建用户

一次创建最多 100 个用户。部分用户创建失败时返回多状态码。

**请求**

| 方法 | 路径 |
|------|------|
| `POST` | `/api/users/batch` |

**请求体参数**

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `users` | CreateUserRequest[] | 是 | 用户列表，单次最多 100 个 |

**响应**

| 状态码 | 说明 |
|--------|------|
| `201` | 全部创建成功 |
| `207` | 部分创建成功（包含错误信息） |
| `400` | 请求格式错误 |

**响应体结构：**

| 字段 | 类型 | 说明 |
|------|------|------|
| `created` | User[] | 成功创建的用户列表 |
| `errors` | object[] | 创建失败的索引和原因 |

**调用示例：**
```bash
curl -X POST http://localhost:3000/api/users/batch \
  -H "Content-Type: application/json" \
  -d '{
    "users": [
      {"name": "用户A", "email": "usera@example.com"},
      {"name": "用户B", "email": "userb@example.com"}
    ]
  }'
```

**成功响应示例（201）：**
```json
{
  "created": [
    {
      "id": "10",
      "name": "用户A",
      "email": "usera@example.com",
      "role": "user",
      "createdAt": "2026-05-13T08:35:00.000Z",
      "updatedAt": null
    },
    {
      "id": "11",
      "name": "用户B",
      "email": "userb@example.com",
      "role": "user",
      "createdAt": "2026-05-13T08:35:00.000Z",
      "updatedAt": null
    }
  ],
  "errors": []
}
```

**部分失败响应示例（207）：**
```json
{
  "created": [
    {
      "id": "12",
      "name": "正常用户",
      "email": "good@example.com",
      "role": "user",
      "createdAt": "2026-05-13T08:35:01.000Z",
      "updatedAt": null
    }
  ],
  "errors": [
    {
      "index": 1,
      "errors": ["email 格式无效"]
    },
    {
      "index": 2,
      "errors": ["邮箱已被使用"]
    }
  ]
}
```

---

### 4.9 用户统计

获取用户总数及按角色分布统计。

**请求**

| 方法 | 路径 |
|------|------|
| `GET` | `/api/users/stats` |

**参数**

无

**响应**

| 状态码 | 说明 |
|--------|------|
| `200` | 成功返回统计信息 |

**响应体结构：**

| 字段 | 类型 | 说明 | 示例 |
|------|------|------|------|
| `total` | integer | 用户总数 | `3` |
| `byRole.admin` | integer | 管理员数量 | `1` |
| `byRole.user` | integer | 普通用户数量 | `2` |
| `byRole.guest` | integer | 访客数量 | `0` |

**调用示例：**
```bash
curl http://localhost:3000/api/users/stats
```

**响应示例：**
```json
{
  "total": 3,
  "byRole": {
    "admin": 1,
    "user": 2,
    "guest": 0
  }
}
```

---

## 5. 错误码说明

| 错误码 | HTTP 状态码 | 说明 |
|--------|-------------|------|
| `USER_NOT_FOUND` | 404 | 请求的用户 ID 不存在 |
| `VALIDATION_ERROR` | 400 | 请求参数校验失败，详见 `details` 字段 |
| `EMAIL_EXISTS` | 409 | 提供的邮箱已被其他用户使用 |
| `ENDPOINT_NOT_FOUND` | 404 | 请求的 API 路径不存在 |
| `INTERNAL_ERROR` | 500 | 服务器内部错误 |
| `INVALID_BATCH` | 400 | 批量请求格式错误（非数组或为空） |
| `BATCH_TOO_LARGE` | 400 | 批量请求超过 100 个上限 |

---

## 6. 状态码速查

| 状态码 | 含义 | 使用场景 |
|--------|------|----------|
| `200 OK` | 成功 | 获取/更新成功 |
| `201 Created` | 创建成功 | 创建用户/批量创建 |
| `204 No Content` | 删除成功 | 删除用户 |
| `207 Multi-Status` | 部分成功 | 批量创建部分失败 |
| `400 Bad Request` | 请求参数错误 | 验证失败/格式错误 |
| `404 Not Found` | 资源不存在 | 用户不存在/端点不存在 |
| `409 Conflict` | 资源冲突 | 邮箱重复 |
| `500 Internal Server Error` | 服务器错误 | 未预期的错误 |
