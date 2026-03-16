# CRM 系统 API 接口文档

## 项目说明

这是一个基于 Flask 的 CRM 系统，支持：
- Web 界面（浏览器访问）
- JSON API 接口（第三方调用）

## 项目结构

```
crm-project/
├── app.py              # 主应用（后端路由+API接口）
├── models.py           # 数据库模型
├── config.py           # 配置文件
├── requirements.txt    # Python依赖
├── templates/          # HTML模板
├── instance/           # SQLite数据库
└── API接口文档.md       # API文档
```

## 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 启动服务
```bash
python app.py
```

### 3. 访问系统
- Web界面：http://localhost:5000
- 默认账号：`admin` / `123456`

---

## API 接口

### 基础信息

- **Base URL**: `http://localhost:5000`
- **认证方式**: Session Cookie
- **响应格式**: JSON
- **所有API都需要登录后才能访问**

---

## 认证接口

### 登录

```bash
curl -c cookies.txt -X POST http://localhost:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"123456"}'
```

**参数**
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| username | string | 是 | 用户名 |
| password | string | 是 | 密码 |

**响应**
```json
{
  "success": true,
  "message": "登录成功",
  "data": {
    "id": 1,
    "username": "admin"
  }
}
```

---

## 机会管理接口

### 1. 获取我的机会列表

```bash
curl -b cookies.txt http://localhost:5000/api/opportunities
```

**响应**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "name": "机会名称",
      "customer_name": "客户名称",
      "amount": 10000.00,
      "stage": "初步接触",
      "owner": "admin",
      "is_public": false,
      "expected_close_date": "2024-12-31",
      "description": "描述",
      "created_at": "2024-01-01 10:00:00",
      "updated_at": "2024-01-01 10:00:00"
    }
  ]
}
```

---

### 2. 获取公海列表

```bash
curl -b cookies.txt http://localhost:5000/api/public
```

**响应**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "name": "机会名称",
      "customer_name": "客户名称",
      "amount": 10000.00,
      "stage": "初步接触",
      "owner": "admin",
      "is_public": true,
      "public_time": "2024-01-01 12:00:00",
      "expected_close_date": "2024-12-31",
      "description": "描述",
      "created_at": "2024-01-01 10:00:00",
      "updated_at": "2024-01-01 10:00:00"
    }
  ]
}
```

---

### 3. 新增机会

```bash
curl -b cookies.txt -X POST http://localhost:5000/api/opportunities \
  -H "Content-Type: application/json" \
  -d '{
    "name": "机会名称",
    "customer_name": "客户名称",
    "amount": 10000,
    "stage": "初步接触",
    "expected_close_date": "2024-12-31",
    "description": "描述内容"
  }'
```

**参数**
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| name | string | 是 | 机会名称 |
| customer_name | string | 是 | 客户名称 |
| amount | float | 否 | 金额 |
| stage | string | 是 | 阶段 |
| expected_close_date | string | 否 | 预计成交日期 (YYYY-MM-DD) |
| description | string | 否 | 描述 |

**阶段选项**: 初步接触、需求确认、方案报价、谈判中、已赢单、已输单

---

### 4. 获取机会详情

```bash
curl -b cookies.txt http://localhost:5000/api/opportunities/1
```

---

### 5. 编辑机会

```bash
curl -b cookies.txt -X PUT http://localhost:5000/api/opportunities/1 \
  -H "Content-Type: application/json" \
  -d '{
    "name": "新名称",
    "customer_name": "客户名称",
    "amount": 20000,
    "stage": "需求确认",
    "owner": "admin",
    "expected_close_date": "2025-01-01",
    "description": "更新描述"
  }'
```

---

### 6. 删除机会

```bash
curl -b cookies.txt -X DELETE http://localhost:5000/api/opportunities/1
```

---

### 7. 认领机会

```bash
curl -b cookies.txt -X POST http://localhost:5000/api/opportunities/1/claim
```

---

## 跟进记录接口

### 1. 获取跟进记录列表

```bash
curl -b cookies.txt http://localhost:5000/api/opportunities/1/follow_ups
```

**响应**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "opportunity_id": 1,
      "follow_up_time": "2024-01-01 10:30:00",
      "method": "电话",
      "content": "跟进内容",
      "operator": "admin",
      "created_at": "2024-01-01 10:30:00"
    }
  ]
}
```

---

### 2. 新增跟进记录

```bash
curl -b cookies.txt -X POST http://localhost:5000/api/opportunities/1/follow_ups \
  -H "Content-Type: application/json" \
  -d '{
    "follow_up_time": "2024-12-31T10:30",
    "method": "电话",
    "content": "跟进内容至少5个字"
  }'
```

**参数**
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| follow_up_time | string | 是 | 跟进时间 (YYYY-MM-DDTHH:MM) |
| method | string | 是 | 跟进方式 |
| content | string | 是 | 跟进内容 (至少5个字) |

**跟进方式选项**: 电话、邮件、拜访、微信、其他

---

### 3. 编辑跟进记录

```bash
curl -b cookies.txt -X PUT http://localhost:5000/api/follow_ups/1 \
  -H "Content-Type: application/json" \
  -d '{
    "follow_up_time": "2024-12-31T10:30",
    "method": "电话",
    "content": "更新后的跟进内容"
  }'
```

---

### 4. 删除跟进记录

```bash
curl -b cookies.txt -X DELETE http://localhost:5000/api/follow_ups/1
```

---

## 完整调用示例

```bash
# 1. 登录
curl -c cookies.txt -X POST http://localhost:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"123456"}'

# 2. 获取机会列表
curl -b cookies.txt http://localhost:5000/api/opportunities

# 3. 创建机会
curl -b cookies.txt -X POST http://localhost:5000/api/opportunities \
  -H "Content-Type: application/json" \
  -d '{"name":"测试机会","customer_name":"测试客户","amount":50000,"stage":"初步接触"}'

# 4. 获取跟进记录
curl -b cookies.txt http://localhost:5000/api/opportunities/1/follow_ups

# 5. 添加跟进记录
curl -b cookies.txt -X POST http://localhost:5000/api/opportunities/1/follow_ups \
  -H "Content-Type: application/json" \
  -d '{"follow_up_time":"2024-12-31T10:30","method":"电话","content":"初次沟通，客户有意向"}'
```

---

## 错误响应

**参数错误**
```json
{
  "success": false,
  "message": "缺少必填参数"
}
```

**未登录**
```html
<!doctype html>
<html lang=en>
<title>Redirecting...</title>
```

**资源不存在**
```json
{
  "success": false,
  "message": "404 Not Found"
}
```

---

## 公海规则

- 机会超过2分钟没有跟进记录，会自动从"我的机会"掉落公海
- 任何人都可以认领公海中的机会
- 认领后机会归认领人所有
