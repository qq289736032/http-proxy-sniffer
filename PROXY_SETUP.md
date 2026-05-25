# 代理一键设置和恢复指南

## 快速开始

### 一键启动（自动设置代理）

```bash
cd /Users/jisen/project/WorkTool/http-proxy-sniffer
./run.sh
```

**这个脚本会自动**:
1. ✅ 检查虚拟环境
2. ✅ 检查 CA 证书
3. ✅ 设置系统代理为 `127.0.0.1:8888`
4. ✅ 启动代理服务
5. ✅ 停止时自动恢复系统代理

### 一键恢复（停止代理）

在代理运行的终端中按 `Ctrl+C`，脚本会自动：
1. ✅ 停止代理服务
2. ✅ 恢复系统代理设置

## 详细步骤

### 第一次使用

#### 1. 安装依赖

```bash
cd /Users/jisen/project/WorkTool/http-proxy-sniffer
python3 -m venv venv
source venv/bin/activate
pip install -e .
```

#### 2. 安装 CA 证书

```bash
http-sniffer install-cert
```

#### 3. 启动代理

```bash
./run.sh
```

### 后续使用

只需运行：

```bash
cd /Users/jisen/project/WorkTool/http-proxy-sniffer
./run.sh
```

## 工作原理

### 启动流程

```
./run.sh
  ↓
检查虚拟环境
  ↓
检查 CA 证书
  ↓
python proxy_manager.py enable
  ├─ 获取 Wi-Fi 网络名称
  ├─ 设置 HTTP 代理: 127.0.0.1:8888
  ├─ 设置 HTTPS 代理: 127.0.0.1:8888
  └─ 保存配置到 ~/.http-sniffer/proxy_config.json
  ↓
启动 mitmdump 代理服务
  ↓
等待用户按 Ctrl+C
```

### 停止流程

```
用户按 Ctrl+C
  ↓
触发 cleanup 函数
  ↓
停止 mitmdump
  ↓
python proxy_manager.py disable
  ├─ 读取保存的配置
  ├─ 禁用 HTTP 代理
  ├─ 禁用 HTTPS 代理
  └─ 删除配置文件
  ↓
完成
```

## 手动管理代理

如果需要手动管理代理，可以使用 `proxy_manager.py`：

### 启用代理

```bash
python proxy_manager.py enable
```

### 禁用代理

```bash
python proxy_manager.py disable
```

### 查看状态

```bash
python proxy_manager.py status
```

## 常见问题

### Q: 启动时提示需要输入密码

A: 这是正常的。设置系统代理需要管理员权限，所以需要输入 macOS 密码。

### Q: 代理启动后 Chrome 无法访问网站

A: 
1. 检查代理是否正确启用: `python proxy_manager.py status`
2. 重启 Chrome
3. 清除 Chrome 缓存

### Q: 停止代理后系统代理没有恢复

A: 手动恢复：
```bash
python proxy_manager.py disable
```

或者手动在系统设置中移除代理：
- 系统设置 → 网络 → Wi-Fi → 高级 → 代理
- 取消勾选 HTTP 和 HTTPS 代理

### Q: 如何查看捕获的数据

A: 在另一个终端中运行：

```bash
# 查看文件列表
ls -lh ~/.http-sniffer/captures/

# 查看请求
cat ~/.http-sniffer/captures/*_request.json | jq .

# 查看响应
cat ~/.http-sniffer/captures/*_response.json | jq .

# 查看最新的请求
ls -t ~/.http-sniffer/captures/*_request.json | head -1 | xargs cat | jq .
```

### Q: 如何只抓取特定的请求

A: 编辑 `config.yaml` 中的过滤规则：

```yaml
capture:
  filters:
    domains:
      - "*.deepseek.com"
    paths:
      - "/api/v0/chat/completion"
    methods:
      - "POST"
```

然后重启代理。

## 配置文件位置

- **代理配置**: `~/.http-sniffer/proxy_config.json`
- **捕获数据**: `~/.http-sniffer/captures/`
- **应用配置**: `/Users/jisen/project/WorkTool/http-proxy-sniffer/config.yaml`

## 支持的操作系统

| 操作系统 | 自动设置 | 手动设置 |
|---------|---------|---------|
| macOS | ✅ 完全支持 | 系统设置 |
| Linux | ⚠️ 需要手动 | 系统设置 |
| Windows | ⚠️ 需要手动 | 系统设置 |

## 故障排除

### 问题: 代理启动失败

**检查清单**:
1. ✅ 虚拟环境是否激活
2. ✅ CA 证书是否已安装
3. ✅ 端口 8888 是否被占用
4. ✅ 是否有管理员权限

**解决方案**:
```bash
# 检查端口占用
lsof -i :8888

# 如果被占用，修改 config.yaml 中的端口
# 然后重启代理
```

### 问题: 无法设置系统代理

**原因**: 可能需要管理员权限

**解决方案**:
```bash
# 手动设置
sudo python proxy_manager.py enable

# 或者手动在系统设置中设置
```

### 问题: Chrome 显示代理错误

**解决方案**:
1. 清除 Chrome 缓存
2. 重启 Chrome
3. 检查代理是否正确启用

## 高级用法

### 使用不同的端口

编辑 `config.yaml`:

```yaml
proxy:
  port: 9999  # 改为其他端口
```

然后重启代理。

### 只抓取特定域名

编辑 `config.yaml`:

```yaml
capture:
  filters:
    domains:
      - "api.deepseek.com"  # 只抓取这个域名
```

### 增加日志详细度

编辑 `config.yaml`:

```yaml
logging:
  level: DEBUG
  detail_level: 3  # 最详细
```

## 脚本说明

### run.sh

主启动脚本，自动处理所有设置和清理。

**功能**:
- 检查虚拟环境
- 检查 CA 证书
- 自动设置系统代理
- 启动代理服务
- 停止时自动恢复代理

### proxy_manager.py

代理管理工具，可独立使用。

**命令**:
```bash
python proxy_manager.py enable    # 启用代理
python proxy_manager.py disable   # 禁用代理
python proxy_manager.py status    # 显示状态
```

## 安全提示

1. ✅ 只在本地使用代理
2. ✅ 不要在公共网络上使用
3. ✅ 使用完后及时禁用代理
4. ✅ 定期检查捕获的数据

## 获取帮助

如有问题，请查看：
- [README.md](README.md) - 项目文档
- [QUICKSTART.md](QUICKSTART.md) - 快速开始
- [docs/DEEPSEEK_API.md](docs/DEEPSEEK_API.md) - API 文档

---

**提示**: 使用 `./run.sh` 是最简单的方式，它会自动处理所有设置和清理。
