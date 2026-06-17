# AI 模拟面试系统 - 前端

一个基于 Vue 3 + TypeScript + Tailwind CSS 的 AI 模拟面试系统前端项目。

## 功能特性

- ✅ 用户登录/注册界面
- ✅ 简历上传功能（支持 PDF、DOC、DOCX）
- ✅ AI 面试官对话界面
- ✅ 面试记录保存和评分系统
- ✅ 响应式设计

## 技术栈

- Vue 3 (Composition API)
- TypeScript
- Vue Router
- Tailwind CSS
- Vite

## 项目结构

```
qianduan/
├── src/
│   ├── components/        # 组件目录
│   │   ├── Navbar.vue         # 导航栏组件
│   │   ├── InterviewChat.vue # 面试聊天组件
│   │   └── ResumeUpload.vue  # 简历上传组件
│   ├── pages/          # 页面目录
│   │   ├── Login.vue         # 登录页
│   │   ├── Home.vue          # 首页
│   │   ├── Interview.vue     # 面试页
│   │   └── Records.vue        # 记录页
│   ├── router/         # 路由配置
│   ├── api/            # API 接口
│   ├── types/          # 类型定义
│   ├── App.vue
│   ├── main.ts
│   └── style.css
├── package.json
├── vite.config.ts
├── tailwind.config.js
└── tsconfig.json
```

## 快速开始

### 安装依赖

```bash
npm install
```

### 启动开发服务器

```bash
npm run dev
```

### 构建生产版本

```bash
npm run build
```

### 预览生产构建

```bash
npm run preview
```

## API 接口说明

所有 API 接口都在 `src/api/index.ts` 中定义，目前使用模拟数据。需要后端实现后，需要替换为真实的 API 调用。

### Auth API
- `POST /api/auth/login` - 用户登录

### Resume API
- `POST /api/resume/upload` - 上传简历

### Interview API
- `POST /api/interview/start` - 开始面试
- `POST /api/interview/answer` - 发送回答
- `POST /api/interview/end` - 结束面试

### Records API
- `GET /api/records` - 获取面试记录列表
- `GET /api/records/:id` - 获取面试记录详情

## 配色方案

- 主色：深蓝色 (#1E3A8A)
- 辅助色：青色 (#06B6D4)
- 背景：浅灰 (#F9FAFB)

## 后续开发建议

1. 实现用户认证守卫
2. 添加更多面试题目类型选择
3. 增加面试分析报告
4. 支持多种语言切换
5. 添加面试练习模式
6. 实时语音输入/输出

## 更多功能...
