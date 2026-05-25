# 从 kiro-proxy-assistant 提取的说明

## 提取过程

本项目是从 `kiro-proxy-assistant` 中提取出来的通用代理抓包工具。以下是提取过程中的关键决策和映射。

## 源项目信息

- **源项目**: kiro-proxy-assistant
- **源项目路径**: `/Users/jisen/project/WorkTool/kiro-proxy-assistant`
- **提取日期**: 2026-05-25
- **提取版本**: 0.1.0

## 代码映射

### 保留的代码

#### 1. CaptureManager（捕获管理器）

**源文件**: `src/kiro_proxy/kiro_mitmproxy.py`

**源代码**:
```python
class CaptureManager:
    """原始数据捕获管理器，用于记录未知包结构和调试信息。"""
    
    def __init__(self, config: Dict):
        self.enabled = config.get("enable_capture", False)
        self.capture_path = Path(config.get("capture_path", "~/.kiro-proxy/captures/")).expanduser()
        
        if self.enabled:
            self.capture_path.mkdir(parents=True, exist_ok=True)
            logger.info(f"Capture enabled, path: {self.capture_path}")
    
    def capture_request(self, flow: http.HTTPFlow, metadata: Dict[str, Any]) -> Optional[str]:
        """捕获原始请求数据。"""
        ...
    
    def capture_response(self, capture_id: str, response_data: Dict[str, Any], metadata: Dict[str, Any]) -> None:
        """捕获响应数据。"""
        ...
```

**新位置**: `src/http_sniffer/capture.py`

**改进**:
- 移除 Kiro 特定的元数据
- 添加高级配置选项（max_body_size、save_binary 等）
- 改进错误处理
- 添加详细的日志记录

#### 2. FilterEngine（过滤引擎）

**源代码**: 新创建（kiro-proxy-assistant 中没有通用的过滤引擎）

**新位置**: `src/http_sniffer/filter.py`

**功能**:
- 按域名过滤（支持通配符）
- 按路径过滤（支持通配符）
- 按 HTTP 方法过滤
- 排除规则

#### 3. Config（配置管理）

**源代码**: 新创建（基于 kiro-proxy-assistant 的配置思想）

**新位置**: `src/http_sniffer/config.py`

**功能**:
- YAML 配置文件加载
- 默认配置合并
- 环境变量支持

#### 4. CertManager（证书管理）

**源代码**: 新创建（基于 kiro-proxy-assistant 的证书管理思想）

**新位置**: `src/http_sniffer/cert_manager.py`

**功能**:
- 生成 mitmproxy CA 证书
- 安装到系统信任存储
- 移除证书
- 跨平台支持（macOS、Linux、Windows）

### 移除的代码

#### 1. RequestConverter（请求转换器）

**源文件**: `src/kiro_proxy/request_converter.py`

**原因**: Kiro 特定的逻辑，不适用于通用代理

**功能**:
- 将 Kiro 的 `conversationState` 转换为 OpenAI 格式
- 提取消息历史
- 处理工具调用

#### 2. ResponseAdapter（响应适配器）

**源文件**: `src/kiro_proxy/response_adapter.py`

**原因**: Kiro 特定的逻辑，不适用于通用代理

**功能**:
- 将 OpenAI 响应转换为 AWS EventStream 格式
- 处理工具调用响应

#### 3. EventStreamEncoder/Decoder（EventStream 编解码）

**源文件**: `src/kiro_proxy/eventstream.py`

**原因**: AWS EventStream 是 Kiro 特定的协议

**功能**:
- 编码/解码 AWS EventStream 二进制格式
- CRC32 校验

**注意**: 可在未来版本中作为可选扩展添加

#### 4. ModelRouter（模型路由）

**源文件**: `src/kiro_proxy/model_router.py`

**原因**: Kiro 特定的逻辑

**功能**:
- 三层模型选择（override → 用户选择 → 内容分析）
- 任务类型识别

#### 5. ProviderRouter（Provider 路由）

**源文件**: `src/kiro_proxy/providers/`

**原因**: Kiro 特定的 LLM 后端路由

**功能**:
- DirectProvider（直连 API）
- LiteLLMProvider（通过 LiteLLM 代理）

## 架构差异

### kiro-proxy-assistant

```
Kiro IDE
   ↓
HTTP Request (conversationState)
   ↓
RequestConverter (conversationState → OpenAI)
   ↓
ModelRouter (选择模型)
   ↓
ProviderRouter (选择 Provider)
   ↓
LLM Backend (OpenAI API)
   ↓
ResponseAdapter (OpenAI → EventStream)
   ↓
HTTP Response (EventStream)
   ↓
Kiro IDE
```

### http-proxy-sniffer

```
任何应用
   ↓
HTTP Request
   ↓
FilterEngine (检查是否应该捕获)
   ↓
CaptureManager (保存请求)
   ↓
代理转发请求
   ↓
HTTP Response
   ↓
CaptureManager (保存响应)
   ↓
任何应用
```

## 配置差异

### kiro-proxy-assistant

```yaml
proxy:
  host: 127.0.0.1
  port: 9080

model_routing:
  override: null
  content_analysis: true

direct_providers:
  deepseek:
    base_url: https://api.deepseek.com/v1
    api_key: ${DEEPSEEK_API_KEY}
    models:
      - deepseek-chat

litellm:
  enabled: true
  base_url: http://localhost:4000
  api_key: ${LITELLM_API_KEY}
```

### http-proxy-sniffer

```yaml
proxy:
  host: 127.0.0.1
  port: 8888

capture:
  enabled: true
  path: ~/.http-sniffer/captures/
  filters:
    domains:
      - "*.deepseek.com"
    paths:
      - "/api/*"
    methods:
      - "POST"
```

## 测试

### 新增测试

- `tests/test_filter.py` - 过滤引擎测试
- `tests/test_config.py` - 配置管理测试

### 未来测试

- `tests/test_capture.py` - 捕获管理器测试
- `tests/test_cert_manager.py` - 证书管理器测试
- `tests/test_proxy.py` - 代理集成测试

## 依赖差异

### kiro-proxy-assistant

```
mitmproxy>=10.0
click>=8.0
pyyaml>=6.0
httpx>=0.24.0
litellm>=1.0
```

### http-proxy-sniffer

```
mitmproxy>=10.0
click>=8.0
pyyaml>=6.0
httpx>=0.24.0
```

**移除的依赖**:
- `litellm` - 不需要 LLM 后端路由

## 文档

### 新增文档

- `README.md` - 项目文档
- `QUICKSTART.md` - 快速开始指南
- `PROJECT_SUMMARY.md` - 项目总结
- `EXTRACTION_NOTES.md` - 本文件

## 未来改进

### 短期

1. 添加更多测试覆盖
2. 添加 Web UI 查看捕获数据
3. 支持导出为 HAR 格式

### 中期

1. 添加 EventStream 支持（可选）
2. 添加请求/响应修改功能
3. 添加性能分析

### 长期

1. 插件系统
2. 分布式代理支持
3. 云存储集成

## 许可证

两个项目都采用 MIT 许可证。

## 相关资源

- [kiro-proxy-assistant](https://github.com/qq289736032/kiro-proxy-assistant)
- [mitmproxy 文档](https://docs.mitmproxy.org/)
- [AWS EventStream 协议](https://docs.aws.amazon.com/general/latest/gr/aws_service_terms.html)
