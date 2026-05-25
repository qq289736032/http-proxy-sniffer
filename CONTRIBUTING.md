# 贡献指南

感谢你对 HTTP Proxy Sniffer 的兴趣！

## 开发设置

```bash
# 克隆仓库
git clone https://github.com/qq289736032/http-proxy-sniffer.git
cd http-proxy-sniffer

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装开发依赖
pip install -e ".[dev]"
```

## 运行测试

```bash
pytest tests/ -v
```

## 代码风格

使用 Black 进行代码格式化：

```bash
black src/ tests/
```

使用 Flake8 进行代码检查：

```bash
flake8 src/ tests/
```

## 提交 PR

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 开启 Pull Request

## 报告 Bug

请在 GitHub Issues 中报告 bug，包括：

- 系统信息（OS、Python 版本）
- 复现步骤
- 预期行为
- 实际行为
- 日志输出

## 许可证

本项目采用 MIT 许可证。
