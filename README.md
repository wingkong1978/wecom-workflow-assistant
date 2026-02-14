# 企业微信工作流助手

基于 Claude AI 的企业微信智能工作流助手，支持消息自动处理、智能审批、任务管理等功能。

## 🎯 核心功能

- **智能消息处理**：自动识别用户意图，提供智能回复
- **工作流引擎**：支持审批、任务分配、会议安排等工作流
- **📊 Excel 智能分析**：上传 Excel 文件，提取字段、筛选数据、统计分析
- **Claude AI 集成**：强大的自然语言理解和生成能力
- **定时任务**：定时提醒、日报生成等自动化功能

## 🏗️ 项目结构

```
wecom-workflow-assistant/
├── src/
│   ├── core/
│   │   ├── wecom_bot.py          # 企业微信机器人核心
│   │   ├── workflow_engine.py     # 工作流引擎
│   │   ├── ai_assistant.py        # Claude AI 助手
│   │   ├── excel_analyzer.py      # 📊 Excel 分析器
│   │   └── excel_handler.py       # 📊 Excel 处理器
│   ├── api/
│   │   └── server.py              # Flask API 服务
│   ├── workflows/
│   │   ├── approval.py            # 审批工作流
│   │   ├── task.py                # 任务管理工作流
│   │   └── meeting.py             # 会议安排工作流
│   └── utils/
│       ├── config.py              # 配置管理
│       └── logger.py              # 日志工具
├── config/
│   └── config.yaml                # 配置文件
├── tests/                         # 测试用例
├── docs/                          # 文档
│   ├── EXCEL_USAGE.md             # 📊 Excel 使用指南
│   └── CODE_REVIEW.md             # 代码审查报告
├── scripts/                       # 脚本
├── main.py                        # 入口文件
└── requirements.txt               # 依赖
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置企业微信

编辑 `config/config.yaml`：

```yaml
wecom:
  corp_id: "your-corp-id"
  agent_id: "your-agent-id"
  secret: "your-secret"
  token: "your-token"
  encoding_aes_key: "your-encoding-aes-key"
```

### 3. 配置 Claude API

```yaml
claude:
  api_key: "your-claude-api-key"
  base_url: "https://api.anthropic.com"
  model: "claude-sonnet-4-5"
```

### 4. 启动服务

```bash
python main.py
```

## 📖 使用说明

### 消息处理

在企业微信群中@机器人：

- "帮我审批这个报销单" → 触发审批工作流
- "安排明天下午3点的会议" → 触发会议安排
- "提醒我明天上午9点开会" → 设置定时提醒

### 工作流类型

1. **审批工作流**：报销审批、请假审批、采购审批
2. **任务管理**：任务分配、进度跟踪、自动提醒
3. **会议安排**：会议室预订、参会人通知、会议纪要生成
4. **日报周报**：自动生成日报、周报并发送

## 🔧 配置说明

### 企业微信配置

1. 登录企业微信管理后台
2. 创建应用，获取 AgentId 和 Secret
3. 设置接收消息，获取 Token 和 EncodingAESKey

### Claude API 配置

1. 获取 Claude API Key
2. 配置到 config.yaml 中

## 📝 开发计划

- [x] 基础框架搭建
- [x] 企业微信消息收发
- [x] Claude AI 集成
- [x] 工作流引擎
- [ ] 数据库集成
- [ ] Web 管理后台
- [ ] 更多工作流模板

## 📄 License

MIT
