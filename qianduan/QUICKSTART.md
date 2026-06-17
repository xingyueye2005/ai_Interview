# AI 模拟面试系统 - 快速开始指南

## 🎉 已完成功能

### 1. 登录与注册系统
- ✅ 登录页面（邮箱/密码）
- ✅ 注册页面（姓名/邮箱/密码/验证码）
- ✅ 60秒倒计时防止重复发送验证码
- ✅ 路由守卫（未登录跳转登录页）
- ✅ 登录状态保持（localStorage）

### 2. 前端页面
- ✅ 登录页 (`/login`)
- ✅ 首页 (`/`)
- ✅ 模拟面试 (`/interview`)
- ✅ 面试记录 (`/records`)

### 3. Consul 服务发现
- ✅ **npm run dev 自动注册到 Consul**
- ✅ 健康检查端点 (`/health`, `/health/live`, `/health/ready`)
- ✅ 优雅退出自动注销
- ✅ Consul 不可用时也能正常启动

---

## 🚀 启动方式

### 方式一：快速启动（自动尝试 Consul）

```powershell
cd d:\liemian\qianduan
npm install  # 首次需安装依赖
npm run dev
```

这会：
1. ✅ 自动尝试注册服务到 Consul
2. ✅ 如果 Consul 不可用，会警告但继续启动
3. ✅ 启动 Vite 开发服务器
4. ✅ 按 Ctrl+C 时自动从 Consul 注销

然后访问：http://localhost:5173

### 方式二：仅启动前端（不使用 Consul）

```powershell
npm run dev:only
```

### 方式三：手动注册到 Consul

如果已经在运行 `npm run dev:only`，想注册到 Consul：
```powershell
npm run register-consul
```

---

## 📋 命令说明

| 命令 | 说明 |
|------|------|
| `npm run dev` | 自动启动 + 尝试注册 Consul |
| `npm run dev:only` | 仅启动前端 |
| `npm run register-consul` | 单独注册到 Consul |
| `npm run build` | 构建生产版本 |

---

## 🎯 健康检查端点

| 端点 | 说明 |
|------|------|
| `/health` | 主健康检查 |
| `/health/live` | 存活检查 |
| `/health/ready` | 就绪检查 |
| `/api/service-discovery` | 服务发现信息 |

---

## 📝 使用流程

1. **启动 Consul**（可选）: `consul agent -dev`
2. **启动前端**: `npm run dev`
3. **打开浏览器**: http://localhost:5173
4. **首次访问**: 跳转到登录页
5. **注册账号**: 填写信息 → 获取验证码 → 完成注册
6. **自动登录**: 注册成功后自动进入首页
7. **开始使用**: 上传简历 → 开始模拟面试

---

## 💡 提示

- **自动注册**: `npm run dev` 会自动尝试注册到 Consul
- **优雅降级**: 即使 Consul 没运行，前端也能正常启动
- **健康检查**: 健康检查端点始终可用
- **端口占用**: 如果 5173 被占用，Vite 会自动使用其他端口
- **Consul UI**: http://localhost:8500（如果 Consul 运行中）
