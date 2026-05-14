---
name: API 测试
description: 针对 REST 和 GraphQL 端点的全面 API 测试，含契约验证
allowed-tools:
  - Bash
  - Read
  - Write
  - Edit
  - Glob
  - Grep
---

# API 测试技能

## 概述

本技能提供专家级的 API 测试能力，涵盖 REST、GraphQL、认证流程、模式验证及契约测试集成。

## 能力特性

### REST API 测试
- 使用 Supertest/REST Assured 执行 API 测试
- HTTP 方法测试（GET、POST、PUT、PATCH、DELETE）
- 请求头和 Cookie 操作
- 文件上传/下载测试

### GraphQL 测试
- 查询和变更测试
- 订阅测试
- Schema 内省验证
- 变量和片段处理

### 模式验证
- 验证 OpenAPI/Swagger 模式
- 使用 Ajv/Joi 进行响应模式验证
- 从 API 规范自动生成测试用例
- 契约验证

### 认证测试
- OAuth 2.0 流程测试
- JWT Token 验证
- API 密钥认证
- 基于会话的认证

### 性能断言
- 响应时间验证
- 吞吐量测量
- 速率限制验证

### 契约测试
- 消费者契约生成
- 提供方验证
- Pact 集成

## 目标进程

- `api-testing.js` - API 测试实现
- `contract-testing.js` - 契约测试工作流
- `security-testing.js` - API 安全测试
- `performance-testing.js` - API 性能验证

## 依赖项

- `supertest` - HTTP 断言（Node.js）
- `axios` - HTTP 客户端
- `ajv` - JSON 模式验证
- `graphql-request` - GraphQL 客户端

## 使用示例

```javascript
{
  kind: 'skill',
  skill: {
    name: 'api-testing',
    context: {
      action: 'execute-tests',
      baseUrl: 'https://api.example.com',
      specPath: 'openapi.yaml',
      authType: 'bearer',
      validateSchema: true
    }
  }
}
```

## 配置说明

该技能可以从 OpenAPI/Swagger 文件自动发现 API 规范，并生成全面的测试套件。
