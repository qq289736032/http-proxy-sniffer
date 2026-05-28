"""过滤引擎测试。"""

import pytest
from http_sniffer.filter import FilterEngine


class TestFilterEngine:
    """过滤引擎测试。"""

    def test_no_filters_captures_all(self):
        """没有过滤规则时捕获所有请求。"""
        engine = FilterEngine({})
        
        assert engine.should_capture("https://example.com/api/test", "POST")
        assert engine.should_capture("https://example.com/health", "GET")
        assert engine.should_capture("https://other.com/path", "DELETE")

    def test_domain_filter(self):
        """域名过滤。"""
        engine = FilterEngine({
            "domains": ["*.deepseek.com", "api.openai.com"]
        })
        
        assert engine.should_capture("https://api.deepseek.com/chat", "POST")
        assert engine.should_capture("https://chat.deepseek.com/api", "GET")
        assert engine.should_capture("https://api.openai.com/v1/chat", "POST")
        assert not engine.should_capture("https://example.com/api", "POST")

    def test_path_filter(self):
        """路径过滤。"""
        engine = FilterEngine({
            "paths": ["/api/*", "/chat/*"]
        })
        
        assert engine.should_capture("https://example.com/api/test", "POST")
        assert engine.should_capture("https://example.com/chat/message", "GET")
        assert not engine.should_capture("https://example.com/health", "GET")
        assert not engine.should_capture("https://example.com/metrics", "POST")

    def test_method_filter(self):
        """HTTP 方法过滤。"""
        engine = FilterEngine({
            "methods": ["POST", "PUT"]
        })
        
        assert engine.should_capture("https://example.com/api", "POST")
        assert engine.should_capture("https://example.com/api", "PUT")
        assert not engine.should_capture("https://example.com/api", "GET")
        assert not engine.should_capture("https://example.com/api", "DELETE")

    def test_exclude_domains(self):
        """排除域名。"""
        engine = FilterEngine({
            "domains": ["*.example.com"],
            "exclude_domains": ["cdn.example.com", "*.cdn.example.com"]
        })
        
        assert engine.should_capture("https://api.example.com/test", "POST")
        assert not engine.should_capture("https://cdn.example.com/test", "POST")

    def test_exclude_paths(self):
        """排除路径。"""
        engine = FilterEngine({
            "paths": ["/api/*"],
            "exclude_paths": ["/api/health", "/api/metrics"]
        })
        
        assert engine.should_capture("https://example.com/api/test", "POST")
        assert not engine.should_capture("https://example.com/api/health", "GET")
        assert not engine.should_capture("https://example.com/api/metrics", "GET")

    def test_combined_filters(self):
        """组合过滤规则。"""
        engine = FilterEngine({
            "domains": ["*.deepseek.com"],
            "paths": ["/api/*"],
            "methods": ["POST"],
            "exclude_paths": ["/api/health"]
        })
        
        assert engine.should_capture("https://api.deepseek.com/api/chat", "POST")
        assert not engine.should_capture("https://api.deepseek.com/api/health", "POST")
        assert not engine.should_capture("https://api.deepseek.com/api/chat", "GET")
        assert not engine.should_capture("https://other.com/api/chat", "POST")

    def test_wildcard_patterns(self):
        """通配符模式。"""
        engine = FilterEngine({
            "domains": ["*.example.com", "api?.example.com"],
            "paths": ["/api/*/test", "/chat/[a-z]*"]
        })
        
        assert engine.should_capture("https://sub.example.com/api/v1/test", "POST")
        assert engine.should_capture("https://api1.example.com/api/v2/test", "POST")
        assert not engine.should_capture("https://example.com/api/v1/test", "POST")
