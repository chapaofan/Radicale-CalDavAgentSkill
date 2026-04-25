# Radicale-CalDavAgentSkill

## 项目介绍

Radicale-CalDavAgentSkill 是基于 [Radicale](https://github.com/Kozea/Radicale) 的 CalDAV/CardDAV 服务器的增强版本。Radicale 是一个轻量级的开源 CalDAV/CardDAV 服务器，用于存储和管理日历和联系人数据。

在这个项目中，我们添加了自定义的认证方法（API Key 认证）和集成了 Hermes 和 OpenClaw 的技能模块，以扩展服务器的功能和自动化能力。

## 主要功能

- **CalDAV/CardDAV 支持**：标准的日历和联系人数据存储和管理。
- **API Key 认证**：通过 API Key 进行安全的用户认证。
- **技能集成**：集成 Hermes 和 OpenClaw 技能，用于自动化任务和智能交互。
- **多文件系统存储**：使用多文件系统存储类型，支持高效的数据组织。
- **Docker 支持**：提供 Docker 和 Docker Compose 配置，便于部署。

## 部署方式

### 前提条件

- Docker 和 Docker Compose 已安装。
- 确保端口 5232 未被占用（默认配置）。

### 步骤

1. **克隆项目**：
   ```bash
   git clone https://github.com/your-username/Radicale-CalDavAgentSkill.git
   cd Radicale-CalDavAgentSkill
   ```

2. **配置 API Keys**：
   编辑 `apikeys` 文件，添加您的 API Key。例如：
   ```
   user1:your-api-key-here
   ```

3. **启动服务**：
   使用 Docker Compose 启动：
   ```bash
   docker-compose up -d
   ```

4. **访问服务**：
   - CalDAV/CardDAV 服务器运行在 `http://127.0.0.1:5232`
   - 使用支持 CalDAV/CardDAV 的客户端（如 Thunderbird、Evolution 或移动设备）连接。

### 配置说明

- **config**：Radicale 配置文件，包含服务器、认证、权限、存储等设置。
- **Dockerfile**：用于构建 Radicale 镜像。
- **docker-compose.yml**：定义服务、网络和卷挂载。

### 停止服务

```bash
docker-compose down
```

## 使用说明

- **认证**：客户端需要使用 API Key 进行认证。
- **技能模块**：`skill/` 目录包含技能脚本，如 `caldav_client.py`，用于与 CalDAV 服务器交互。
- **数据存储**：数据存储在 `data/` 目录中。

## 贡献

欢迎贡献代码！请提交 Pull Request 或报告 Issue。

## 许可证

本项目基于 Radicale 的许可证（GPL v3）。请查看 [Radicale 许可证](https://github.com/Kozea/Radicale/blob/master/COPYING)。

## 致谢

- 感谢 [Kozea/Radicale](https://github.com/Kozea/Radicale) 项目提供基础代码。
- 集成 Hermes 和 OpenClaw 技能以增强功能。