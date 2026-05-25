"""过滤规则引擎。"""

import fnmatch
from typing import List, Dict, Optional
from urllib.parse import urlparse


class FilterEngine:
    """过滤规则引擎，用于判断请求是否应该被捕获。"""

    def __init__(self, filters: Dict[str, List[str]]):
        """初始化过滤引擎。
        
        Args:
            filters: 过滤规则字典，包含以下键：
                - domains: 包含的域名列表（支持通配符）
                - paths: 包含的路径列表（支持通配符）
                - methods: 包含的 HTTP 方法列表
                - exclude_domains: 排除的域名列表
                - exclude_paths: 排除的路径列表
                - exclude_methods: 排除的 HTTP 方法列表
        """
        self.include_domains = filters.get("domains", [])
        self.include_paths = filters.get("paths", [])
        self.include_methods = filters.get("methods", [])
        
        self.exclude_domains = filters.get("exclude_domains", [])
        self.exclude_paths = filters.get("exclude_paths", [])
        self.exclude_methods = filters.get("exclude_methods", [])
    
    def should_capture(self, url: str, method: str) -> bool:
        """判断是否应该捕获该请求。
        
        Args:
            url: 请求 URL
            method: HTTP 方法
        
        Returns:
            True 表示应该捕获，False 表示不应该捕获
        """
        parsed = urlparse(url)
        domain = parsed.netloc
        path = parsed.path or "/"
        
        # 1. 检查排除规则（优先级最高）
        if self._matches_any(domain, self.exclude_domains):
            return False
        
        if self._matches_any(path, self.exclude_paths):
            return False
        
        if method in self.exclude_methods:
            return False
        
        # 2. 检查包含规则
        # 如果没有指定包含规则，则默认包含所有
        if not self.include_domains and not self.include_paths and not self.include_methods:
            return True
        
        # 如果指定了包含规则，则必须至少匹配一个
        domain_match = not self.include_domains or self._matches_any(domain, self.include_domains)
        path_match = not self.include_paths or self._matches_any(path, self.include_paths)
        method_match = not self.include_methods or method in self.include_methods
        
        # 所有指定的规则都必须匹配
        return domain_match and path_match and method_match
    
    @staticmethod
    def _matches_any(value: str, patterns: List[str]) -> bool:
        """检查值是否匹配任何一个模式。
        
        Args:
            value: 要检查的值
            patterns: 模式列表（支持通配符 * 和 ?）
        
        Returns:
            True 表示匹配，False 表示不匹配
        """
        for pattern in patterns:
            if fnmatch.fnmatch(value, pattern):
                return True
        return False
