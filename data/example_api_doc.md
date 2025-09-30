# 用户管理API文档

## 概述

用户管理API提供了一套完整的用户操作接口，包括用户创建、查询、更新和删除等功能。

## API列表

### 1. 创建用户

**接口地址**: `POST /api/users`

**请求参数**:

| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| username | string | 是 | 用户名 |
| email | string | 是 | 邮箱地址 |
| password | string | 是 | 密码 |

**请求示例**:

```json
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "secure_password"
}
```

**响应示例**:

```json
{
  "id": 12345,
  "username": "john_doe",
  "email": "john@example.com",
  "created_at": "2023-01-01T12:00:00Z"
}
```

### 2. 查询用户

**接口地址**: `GET /api/users/{id}`

**路径参数**:

| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| id | integer | 是 | 用户ID |

**响应示例**:

```json
{
  "id": 12345,
  "username": "john_doe",
  "email": "john@example.com",
  "created_at": "2023-01-01T12:00:00Z",
  "updated_at": "2023-01-02T14:30:00Z"
}
```

### 3. 更新用户

**接口地址**: `PUT /api/users/{id}`

**路径参数**:

| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| id | integer | 是 | 用户ID |

**请求参数**:

| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| username | string | 否 | 用户名 |
| email | string | 否 | 邮箱地址 |

### 4. 删除用户

**接口地址**: `DELETE /api/users/{id}`

**路径参数**:

| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| id | integer | 是 | 用户ID |

## 错误码

| 错误码 | 描述 |
|--------|------|
| 400 | 请求参数错误 |
| 401 | 未授权访问 |
| 404 | 用户不存在 |
| 500 | 服务器内部错误 |

## 注意事项

1. 所有API请求都需要通过HTTPS协议
2. 请求和响应数据格式均为JSON
3. 时间格式遵循ISO 8601标准