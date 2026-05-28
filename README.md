# HTTP Proxy Sniffer

A universal HTTPS proxy tool for intercepting and recording HTTP/HTTPS traffic, built on mitmproxy.

[中文文档](README.zh.md)

## Features

- Intercept any HTTPS traffic via mitmproxy
- Flexible filtering by domain, path, and HTTP method (with wildcard support)
- Auto-capture requests/responses as JSON files
- CLI for proxy lifecycle and certificate management

## Install

```bash
git clone https://github.com/qq289736032/http-proxy-sniffer.git
cd http-proxy-sniffer
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Usage

```bash
# Install CA certificate (required once)
http-sniffer install-cert

# Configure filters
cp config.yaml.example config.yaml
# Edit config.yaml

# Start proxy
http-sniffer start

# Set browser proxy to http://127.0.0.1:8888
```

## CLI Commands

| Command | Description |
|---------|-------------|
| `http-sniffer start` | Start proxy |
| `http-sniffer stop` | Stop proxy |
| `http-sniffer status` | Check status |
| `http-sniffer install-cert` | Install CA certificate |
| `http-sniffer remove-cert` | Remove CA certificate |
| `http-sniffer check-cert` | Check certificate status |

## Configuration

See [config.yaml.example](config.yaml.example) for all options. Key sections:

```yaml
proxy:
  host: 127.0.0.1
  port: 8888

capture:
  enabled: true
  path: ~/.http-sniffer/captures/
  filters:
    domains: ["*.deepseek.com"]
    paths: ["/api/*"]
    methods: ["POST"]
    exclude_paths: ["/health"]
```

## Capture Format

Each captured request/response pair produces two JSON files:

```
~/.http-sniffer/captures/
├── 20260525_103045_123_api_deepseek_com_request.json
└── 20260525_103045_123_api_deepseek_com_response.json
```

## Requirements

- Python 3.9+
- mitmproxy 10.0+

## License

MIT
