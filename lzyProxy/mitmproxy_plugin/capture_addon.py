import mitmproxy
import json
import redis
import time
import random
import asyncio
import hashlib
import aiohttp
import logging
import os
import sys
from logging.handlers import RotatingFileHandler
from mitmproxy import http, ctx

# 从命令行参数获取 task_id
def get_task_id_from_args():
    """从 mitmdump 命令行参数解析 task_id"""
    for i, arg in enumerate(sys.argv):
        if arg == '--set' and i + 1 < len(sys.argv):
            option = sys.argv[i + 1]
            if '=' in option:
                key, value = option.split('=', 1)
                if key == 'task_id':
                    return value
        elif arg.startswith('--set='):
            option = arg[5:]
            if '=' in option:
                key, value = option.split('=', 1)
                if key == 'task_id':
                    return value
    return None

# 配置日志
def setup_logger():
    logger = logging.getLogger('capture')
    logger.setLevel(logging.DEBUG)

    # 避免重复添加handler
    if logger.handlers:
        return logger

    # 创建logs目录
    log_dir = os.path.join(os.path.dirname(__file__), 'logs')
    os.makedirs(log_dir, exist_ok=True)

    # 文件handler - 滚动日志
    file_handler = RotatingFileHandler(
        os.path.join(log_dir, 'capture_addon.log'),
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s'
    )
    file_handler.setFormatter(file_formatter)

    # 控制台handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    console_handler.setFormatter(console_formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger

# 创建logger实例
logger = setup_logger()

class AsyncConfigManager:
    def __init__(self):
        self.api_base = "http://localhost:8000"
        self.session = None
        self._rules = []
        self._weak_config = {'loss_rate': 0, 'delay_ms': 0, 'upload_speed': 0, 'download_speed': 0}
        self._rules_hash = ""
        self._weak_config_hash = ""
        self._last_rules_data = None
        self._last_weak_config_data = None
    
    async def initialize(self):
        """初始化aiohttp会话"""
        if self.session is None:
            # 禁用代理，使用直连
            connector = aiohttp.TCPConnector(
                limit=10,
                ttl_dns_cache=300
            )
            # 不使用代理，直接连接
            self.session = aiohttp.ClientSession(
                connector=connector
            )
    
    async def close(self):
        """关闭aiohttp会话"""
        if self.session:
            await self.session.close()
    
    async def get_rules(self):
        """异步获取规则（带缓存和变化检测）"""
        await self.initialize()
        
        try:
            # 获取原始数据
            raw_data = await self._fetch_raw_rules()
            
            # 计算哈希，检测变化
            data_hash = hashlib.md5(json.dumps(raw_data).encode()).hexdigest()
            if data_hash == self._rules_hash and self._rules:
                return self._rules  # 无变化，返回缓存
            
            # 解析并缓存
            new_rules = raw_data
            self._rules = new_rules
            self._rules_hash = data_hash
            self._last_rules_data = raw_data
            
            return new_rules
        except Exception as e:
            logger.error(f"获取规则失败: {e}")
            return self._rules  # 失败时返回缓存
    
    async def get_weak_config(self):
        """异步获取弱网配置（带缓存和变化检测）"""
        await self.initialize()
        
        try:
            # 获取原始数据
            raw_data = await self._fetch_raw_weak_config()
            
            # 计算哈希，检测变化
            data_hash = hashlib.md5(json.dumps(raw_data).encode()).hexdigest()
            if data_hash == self._weak_config_hash and self._weak_config:
                return self._weak_config  # 无变化，返回缓存
            
            # 解析并缓存
            new_config = {'loss_rate': 0, 'delay_ms': 0, 'upload_speed': 0, 'download_speed': 0}
            for config in raw_data:
                if config.get('is_active'):
                    new_config = {
                        'loss_rate': config.get('loss_rate', 0),
                        'delay_ms': config.get('delay_ms', 0),
                        'upload_speed': config.get('upload_speed', 0),
                        'download_speed': config.get('download_speed', 0)
                    }
                    break
            
            self._weak_config = new_config
            self._weak_config_hash = data_hash
            self._last_weak_config_data = raw_data
            
            return new_config
        except Exception as e:
            logger.error(f"获取弱网配置失败: {e}")
            return self._weak_config  # 失败时返回缓存
    
    async def _fetch_raw_rules(self):
        """获取原始规则数据"""
        async with self.session.get(f"{self.api_base}/api/rules/") as resp:
            if resp.status == 200:
                return await resp.json()
            return []
    
    async def _fetch_raw_weak_config(self):
        """获取原始弱网配置数据"""
        async with self.session.get(f"{self.api_base}/api/weak-network/") as resp:
            if resp.status == 200:
                return await resp.json()
            return []

class RuleMatcher:
    def __init__(self):
        self.rules = []
        self._compiled_rules = {}  # 缓存编译后的规则

    def update_rules(self, rules):
        """更新规则"""
        self.rules = rules
        self._compiled_rules = {}

    def match(self, flow, rule):
        """匹配规则（带缓存）"""
        rule_id = id(rule)
        if rule_id not in self._compiled_rules:
            # 编译并缓存规则条件
            try:
                conditions = json.loads(rule.get('conditions', '{}'))
                self._compiled_rules[rule_id] = conditions
            except Exception as e:
                logger.error(f"编译规则失败: {e}")
                self._compiled_rules[rule_id] = {}

        conditions = self._compiled_rules[rule_id]

        # 使用新的评估逻辑
        flow_data = self._build_flow_data(flow)
        return self.evaluate_conditions(conditions, flow_data)

    def _build_flow_data(self, flow):
        """构建 flow 数据结构"""
        return {
            'request': {
                'url': flow.request.url,
                'method': flow.request.method,
                'headers': dict(flow.request.headers),
                'body': flow.request.content.decode('utf-8', errors='ignore') if flow.request.content else None,
            },
            'response': {
                'status_code': flow.response.status_code if hasattr(flow, 'response') and flow.response else None,
                'headers': dict(flow.response.headers) if hasattr(flow, 'response') and flow.response else {},
                'body': flow.response.content.decode('utf-8', errors='ignore') if hasattr(flow, 'response') and flow.response and flow.response.content else None,
            }
        }

    def evaluate_conditions(self, conditions, flow_data):
        """
        递归评估嵌套条件
        """
        if conditions is None:
            return True

        if not isinstance(conditions, dict):
            return False

        # 检查类型
        node_type = conditions.get('type')

        if node_type == 'logic':
            return self._evaluate_logic(conditions, flow_data)
        elif node_type == 'condition':
            return self._evaluate_condition(conditions, flow_data)
        else:
            # 简单条件格式（兼容旧格式）
            return self._evaluate_simple_condition(conditions, flow_data)

    def _evaluate_logic(self, node, flow_data):
        """评估逻辑节点"""
        operator = node.get('operator', '').lower()

        if operator == 'and':
            children = node.get('children', [])
            return all(self.evaluate_conditions(child, flow_data) for child in children)

        elif operator == 'or':
            children = node.get('children', [])
            return any(self.evaluate_conditions(child, flow_data) for child in children)

        elif operator == 'not':
            child = node.get('child')
            return not self.evaluate_conditions(child, flow_data)

        elif operator == 'single':
            # single: 单个条件，不需要逻辑组合
            children = node.get('children', [])
            if children and len(children) > 0:
                return self.evaluate_conditions(children[0], flow_data)
            return False

        return False

    def _evaluate_condition(self, condition, flow_data):
        """评估单个条件"""
        field = condition.get('field', '')
        operator = condition.get('operator', '')
        expected_value = condition.get('value')

        # 获取字段值
        field_value = self._get_field_value(field, flow_data)

        # 根据操作符评估
        return self._compare_values(field_value, operator, expected_value)

    def _evaluate_simple_condition(self, condition, flow_data):
        """评估简单条件（兼容旧格式）"""
        url = flow_data['request']['url']
        method = flow_data['request']['method']

        if 'url' in condition:
            if condition['url'] not in url:
                return False

        if 'method' in condition:
            if condition['method'] != method:
                return False

        return True

    def _get_field_value(self, field, flow_data):
        """获取字段值"""
        parts = field.split('.')
        current = flow_data

        for part in parts:
            if isinstance(current, dict):
                current = current.get(part)
            else:
                return None

        return current

    def _compare_values(self, field_value, operator, expected_value):
        """比较值"""
        import re

        if operator == 'equals':
            return field_value == expected_value

        elif operator == 'not_equals':
            return field_value != expected_value

        elif operator == 'contains':
            if isinstance(field_value, str):
                return expected_value in field_value
            elif isinstance(field_value, list):
                return expected_value in field_value
            return False

        elif operator == 'not_contains':
            if isinstance(field_value, str):
                return expected_value not in field_value
            elif isinstance(field_value, list):
                return expected_value not in field_value
            return True

        elif operator == 'starts_with':
            return isinstance(field_value, str) and field_value.startswith(expected_value)

        elif operator == 'ends_with':
            return isinstance(field_value, str) and field_value.endswith(expected_value)

        elif operator == 'regex_match':
            try:
                return bool(re.search(expected_value, str(field_value) if field_value else ''))
            except re.error:
                return False

        elif operator == 'regex_not_match':
            try:
                return not bool(re.search(expected_value, str(field_value) if field_value else ''))
            except re.error:
                return True

        elif operator == 'greater_than':
            try:
                return float(field_value) > float(expected_value)
            except (ValueError, TypeError):
                return False

        elif operator == 'less_than':
            try:
                return float(field_value) < float(expected_value)
            except (ValueError, TypeError):
                return False

        elif operator == 'exists':
            return field_value is not None

        elif operator == 'not_exists':
            return field_value is None

        return False


class ActionExecutor:
    """动作执行器"""

    def __init__(self):
        self.delayed_actions = []

    def execute(self, action, flow):
        """执行单个动作"""
        action_type = action.get('type')

        if action_type == 'pass':
            return self.execute_pass(action, flow)
        elif action_type == 'block':
            return self.execute_block(action, flow)
        elif action_type == 'delay':
            return self.execute_delay(action, flow)
        elif action_type == 'set_header':
            return self.execute_set_header(action, flow)
        elif action_type == 'add_header':
            return self.execute_add_header(action, flow)
        elif action_type == 'delete_header':
            return self.execute_delete_header(action, flow)
        elif action_type == 'set_body':
            return self.execute_set_body(action, flow)
        elif action_type == 'replace':
            return self.execute_replace(action, flow)
        elif action_type == 'set_query_param':
            return self.execute_set_query_param(action, flow)
        elif action_type == 'add_query_param':
            return self.execute_add_query_param(action, flow)
        elif action_type == 'delete_query_param':
            return self.execute_delete_query_param(action, flow)
        elif action_type == 'set_status_code':
            return self.execute_set_status_code(action, flow)
        else:
            return {
                'action': action,
                'success': False,
                'message': f'Unknown action type: {action_type}'
            }

    def execute_pass(self, action, flow):
        """放行"""
        return {
            'action': action,
            'success': True,
            'message': 'Request passed through',
            'flow_modified': False
        }

    def execute_block(self, action, flow):
        """阻断请求/响应"""
        # mitmproxy 中通过 kill 方法阻断
        flow.kill()
        return {
            'action': action,
            'success': True,
            'message': 'Request/response blocked',
            'flow_modified': True,
            'blocked': True
        }

    def execute_delay(self, action, flow):
        """延迟"""
        import asyncio
        milliseconds = action.get('milliseconds', 0)
        # 在 mitmproxy 中使用 sleep 阻塞
        import time
        time.sleep(milliseconds / 1000)
        return {
            'action': action,
            'success': True,
            'message': f'Delayed {milliseconds}ms',
            'flow_modified': False,
            'delay_ms': milliseconds
        }

    def execute_set_header(self, action, flow):
        """设置请求头"""
        key = action.get('key')
        value = action.get('value')
        target = action.get('target', 'request')

        if target == 'request':
            flow.request.headers[key] = value
        elif hasattr(flow, 'response') and flow.response:
            flow.response.headers[key] = value

        return {
            'action': action,
            'success': True,
            'message': f'Header set: {key}={value}',
            'flow_modified': True
        }

    def execute_add_header(self, action, flow):
        """添加请求头"""
        return self.execute_set_header(action, flow)

    def execute_delete_header(self, action, flow):
        """删除请求头"""
        key = action.get('key')
        target = action.get('target', 'request')

        if target == 'request':
            if key in flow.request.headers:
                del flow.request.headers[key]
        elif hasattr(flow, 'response') and flow.response:
            if key in flow.response.headers:
                del flow.response.headers[key]

        return {
            'action': action,
            'success': True,
            'message': f'Header deleted: {key}',
            'flow_modified': True
        }

    def execute_set_body(self, action, flow):
        """设置请求体/响应体"""
        value = action.get('value')
        target = action.get('target', 'request')

        if target == 'request':
            if isinstance(value, dict):
                value = json.dumps(value).encode('utf-8')
            elif isinstance(value, str):
                value = value.encode('utf-8')
            flow.request.content = value
        elif hasattr(flow, 'response') and flow.response:
            if isinstance(value, dict):
                value = json.dumps(value).encode('utf-8')
            elif isinstance(value, str):
                value = value.encode('utf-8')
            flow.response.content = value

        return {
            'action': action,
            'success': True,
            'message': f'Body set on {target}',
            'flow_modified': True
        }

    def execute_replace(self, action, flow):
        """替换内容"""
        pattern = action.get('pattern')
        replacement = action.get('replacement')
        target = action.get('target', 'request.body')

        # 解析 target
        parts = target.split('.')
        if len(parts) < 2:
            return {
                'action': action,
                'success': False,
                'message': f'Invalid target: {target}'
            }

        target_type = parts[0]  # request 或 response
        target_field = parts[1] if len(parts) > 1 else 'body'

        # 获取内容
        if target_type == 'request':
            content = flow.request.content.decode('utf-8', errors='ignore') if flow.request.content else ''
        elif hasattr(flow, 'response') and flow.response:
            content = flow.response.content.decode('utf-8', errors='ignore') if flow.response.content else ''
        else:
            return {
                'action': action,
                'success': False,
                'message': 'No response available'
            }

        # 执行替换
        new_content = content.replace(pattern, replacement)

        # 设置回去
        if target_type == 'request':
            flow.request.content = new_content.encode('utf-8')
        elif hasattr(flow, 'response') and flow.response:
            flow.response.content = new_content.encode('utf-8')

        return {
            'action': action,
            'success': True,
            'message': f'Replaced pattern in {target}',
            'flow_modified': True
        }

    def execute_set_query_param(self, action, flow):
        """设置查询参数"""
        from urllib.parse import urlparse, urlencode, parse_qs, urlunparse

        key = action.get('key')
        value = action.get('value')

        url = flow.request.url
        parsed = urlparse(url)
        query_params = parse_qs(parsed.query)
        query_params[key] = [value]
        new_query = urlencode(query_params, doseq=True)
        new_url = urlunparse((
            parsed.scheme,
            parsed.netloc,
            parsed.path,
            parsed.params,
            new_query,
            parsed.fragment
        ))
        flow.request.url = new_url

        return {
            'action': action,
            'success': True,
            'message': f'Query param set: {key}={value}',
            'flow_modified': True
        }

    def execute_add_query_param(self, action, flow):
        """添加查询参数"""
        return self.execute_set_query_param(action, flow)

    def execute_delete_query_param(self, action, flow):
        """删除查询参数"""
        from urllib.parse import urlparse, urlencode, parse_qs, urlunparse

        key = action.get('key')

        url = flow.request.url
        parsed = urlparse(url)
        query_params = parse_qs(parsed.query)
        if key in query_params:
            del query_params[key]
        new_query = urlencode(query_params, doseq=True)
        new_url = urlunparse((
            parsed.scheme,
            parsed.netloc,
            parsed.path,
            parsed.params,
            new_query,
            parsed.fragment
        ))
        flow.request.url = new_url

        return {
            'action': action,
            'success': True,
            'message': f'Query param deleted: {key}',
            'flow_modified': True
        }

    def execute_set_status_code(self, action, flow):
        """设置响应状态码"""
        value = action.get('value')
        if hasattr(flow, 'response') and flow.response:
            flow.response.status_code = value

        return {
            'action': action,
            'success': True,
            'message': f'Status code set to {value}',
            'flow_modified': True
        }

class WeakNetworkSimulator:
    def __init__(self):
        self.config = {'loss_rate': 0, 'delay_ms': 0, 'upload_speed': 0, 'download_speed': 0}
    
    async def apply(self):
        """异步应用弱网设置"""
        # 应用丢包
        if random.random() < self.config['loss_rate']:
            # 模拟丢包
            await asyncio.sleep(0.1)
        
        # 应用延迟
        if self.config['delay_ms'] > 0:
            await asyncio.sleep(self.config['delay_ms'] / 1000)
        
        # 应用带宽限制（简化处理）
        if self.config['upload_speed'] > 0:
            # 模拟上传速度限制
            await asyncio.sleep(0.01)
        
        if self.config['download_speed'] > 0:
            # 模拟下载速度限制
            await asyncio.sleep(0.01)

class CaptureAddon:
    def __init__(self):
        self.redis_client = redis.Redis(host='120.26.113.105', port=6379, db=0)
        self.task_id = None
        self.config_manager = AsyncConfigManager()
        self.rule_matcher = RuleMatcher()
        self.weak_simulator = WeakNetworkSimulator()
        self.last_config_update = 0
        self.config_update_interval = 5  # 5秒更新一次配置
        self.update_task = None
    
    def load(self, loader):
        loader.add_option(
            "task_id",
            str,
            "",
            "Task ID for capture"
        )
        loader.add_option(
            "config_update_interval",
            int,
            5,
            "Config update interval in seconds"
        )
    
    def configure(self, updates):
        # 尝试从命令行参数获取 task_id
        if not self.task_id:
            cmd_task_id = get_task_id_from_args()
            if cmd_task_id:
                self.task_id = cmd_task_id

        logger.info(f"插件配置加载: task_id={self.task_id}")
    
    async def periodic_config_update(self):
        """后台定期更新配置"""
        while True:
            try:
                # 更新拦截规则
                rules = await self.config_manager.get_rules()
                self.rule_matcher.update_rules(rules)
                
                # 更新弱网配置
                weak_config = await self.config_manager.get_weak_config()
                self.weak_simulator.config = weak_config
                
                self.last_config_update = time.time()
                logger.info(f"配置更新成功: 规则数={len(rules)}")
                
            except Exception as e:
                logger.error(f"配置更新失败: {e}")
            
            # 等待下一次更新
            await asyncio.sleep(self.config_update_interval)
    
    async def request(self, flow: http.HTTPFlow) -> None:
        # 应用弱网设置
        await self.weak_simulator.apply()

        # 应用拦截规则
        executor = ActionExecutor()
        for rule in self.rule_matcher.rules:
            if rule.get('is_active') and self.rule_matcher.match(flow, rule):
                rule_id = rule.get('id') or 'unknown'
                rule_name = rule.get('name') or '未命名规则'
                logger.info(f"[请求] 规则匹配成功: rule_id={rule_id}, rule_name={rule_name}, url={flow.request.url}")
                try:
                    actions = json.loads(rule.get('actions', '[]'))
                    if isinstance(actions, list):
                        for action in actions:
                            result = executor.execute(action, flow)
                            action_type = action.get('type', 'unknown')
                            if result.get('blocked'):
                                logger.info(f"[请求] 动作执行: action={action_type}, 结果=阻断, url={flow.request.url}")
                                logger.info(f"[请求] 请求被阻断: {flow.request.url}")
                                return
                            else:
                                logger.info(f"[请求] 动作执行: action={action_type}, 结果=成功, url={flow.request.url}")
                    else:
                        # 兼容旧格式
                        if 'requestHeaders' in actions:
                            for key, value in actions['requestHeaders'].items():
                                flow.request.headers[key] = value
                            logger.info(f"[请求] 修改请求头: {list(actions['requestHeaders'].keys())}, url={flow.request.url}")
                        if 'requestBody' in actions and flow.request.content:
                            body = json.loads(flow.request.content.decode('utf-8', errors='ignore'))
                            body.update(actions['requestBody'])
                            flow.request.content = json.dumps(body).encode('utf-8')
                            logger.info(f"[请求] 修改请求体, url={flow.request.url}")
                except Exception as e:
                    logger.error(f"[请求] 应用规则失败: rule_id={rule_id}, error={e}")
        
        # 记录请求开始时间
        flow.request_timestamp = time.time()
        
        # 测试代码：打印baidu.com的请求
        print("!!!!!!!!!!!!!!!!!!!!!!!!!!")
        logger.info(f"=== 所有请求测试 ===")
        logger.info(f"URL: {flow.request.url}")
        logger.info(f"方法: {flow.request.method}")
        if 'baidu.com' in flow.request.url:
            logger.info(f"=== 百度请求测试 ===")
            logger.info(f"URL: {flow.request.url}")
            logger.info(f"方法: {flow.request.method}")
            logger.info(f"Headers: {dict(flow.request.headers)}")
            if flow.request.content:
                logger.info(f"Body: {flow.request.content.decode('utf-8', errors='ignore')}")
            logger.info("===================")
        logger.info("===================")
        
        # 构建请求数据
        logger.info('抓取到请求！！！！！！')
        # 使用 request_timestamp 作为 ID，确保与 response 匹配
        flow.request_timestamp = time.time()
        request_data = {
            'type': 'request',
            'task_id': self.task_id,
            'timestamp': flow.request_timestamp,
            'url': flow.request.url,
            'method': flow.request.method,
            'headers': dict(flow.request.headers),
            'body': flow.request.content.decode('utf-8', errors='ignore') if flow.request.content else None
        }

        # 发布到 Redis
        if self.task_id:
            channel = f'capture:{self.task_id}'
            try:
                result = self.redis_client.publish(channel, json.dumps(request_data))
                logger.info(f"请求已发布到Redis: channel={channel}, subscribers={result}")
            except Exception as e:
                logger.error(f"发布到Redis失败: {e}")
    
    async def response(self, flow: http.HTTPFlow) -> None:
        """
        在response事件中写处理逻辑
        """
        # 应用弱网设置
        await self.weak_simulator.apply()

        # 应用响应拦截规则
        executor = ActionExecutor()
        for rule in self.rule_matcher.rules:
            if rule.get('is_active') and self.rule_matcher.match(flow, rule):
                rule_id = rule.get('id') or 'unknown'
                rule_name = rule.get('name') or '未命名规则'
                logger.info(f"[响应] 规则匹配成功: rule_id={rule_id}, rule_name={rule_name}, url={flow.request.url}")
                try:
                    actions = json.loads(rule.get('actions', '[]'))
                    if isinstance(actions, list):
                        for action in actions:
                            result = executor.execute(action, flow)
                            action_type = action.get('type', 'unknown')
                            if result.get('blocked'):
                                logger.info(f"[响应] 动作执行: action={action_type}, 结果=阻断, url={flow.request.url}")
                                logger.info(f"[响应] 响应被阻断: {flow.request.url}")
                                return
                            else:
                                logger.info(f"[响应] 动作执行: action={action_type}, 结果=成功, url={flow.request.url}")
                    else:
                        # 兼容旧格式
                        if 'responseHeaders' in actions:
                            for key, value in actions['responseHeaders'].items():
                                flow.response.headers[key] = value
                            logger.info(f"[响应] 修改响应头: {list(actions['responseHeaders'].keys())}, url={flow.request.url}")
                        if 'responseBody' in actions and flow.response.content:
                            body = json.loads(flow.response.content.decode('utf-8', errors='ignore'))
                            body.update(actions['responseBody'])
                            flow.response.content = json.dumps(body).encode('utf-8')
                            logger.info(f"[响应] 修改响应体, url={flow.request.url}")
                except Exception as e:
                    logger.error(f"[响应] 应用规则失败: rule_id={rule_id}, error={e}")
        
        # 记录响应时间并计算请求时长
        logger.info('抓取到响应！！！！！！')
        flow.response_timestamp = time.time()
        if hasattr(flow, 'request_timestamp'):
            flow.request_time_ms = int((flow.response_timestamp - flow.request_timestamp) * 1000)
            # 尝试从响应头中获取服务器处理时间
            if 'X-Response-Time' in flow.response.headers:
                flow.server_processing_time = int(flow.response.headers['X-Response-Time'])
            else:
                # 如果没有专门的头，可以通过其他方式估算，例如TTFB
                # 这里使用一个近似值，假设网络延迟大约是总时间的30%
                flow.server_processing_time = int(flow.request_time_ms * 0.7)
        
        # 测试代码：打印baidu.com的响应
        if 'baidu.com' in flow.request.url:
            logger.info(f"=== 百度响应测试 ===")
            logger.info(f"URL: {flow.request.url}")
            logger.info(f"状态码: {flow.response.status_code}")
            logger.info(f"Headers: {dict(flow.response.headers)}")
            if flow.response.content:
                logger.info(f"Body: {flow.response.content.decode('utf-8', errors='ignore')[:500]}...")  # 只显示前500个字符
            if hasattr(flow, 'request_time_ms'):
                logger.info(f"请求时长: {flow.request_time_ms}ms")
            logger.info("===================")
        
        # 构建响应数据
        # 使用 flow.request_timestamp 确保与 request 使用相同的 ID
        response_data = {
            'type': 'response',
            'task_id': self.task_id,
            'timestamp': getattr(flow, 'request_timestamp', time.time()),
            'url': flow.request.url,
            'method': flow.request.method,
            'status_code': flow.response.status_code,
            'headers': dict(flow.response.headers),
            'body': flow.response.content.decode('utf-8', errors='ignore') if flow.response.content else None,
            'request_time_ms': getattr(flow, 'request_time_ms', None),
            'server_processing_time': getattr(flow, 'server_processing_time', None)
        }
        
        # 发布到 Redis
        if self.task_id:
            channel = f'capture:{self.task_id}'
            try:
                result = self.redis_client.publish(channel, json.dumps(response_data))
                logger.info(f"响应已发布到Redis: channel={channel}, subscribers={result}")
            except Exception as e:
                logger.error(f"发布到Redis失败: {e}")

    def running(self):
        """插件启动时执行"""
        # 启动后台配置更新任务
        self.update_task = asyncio.create_task(self.periodic_config_update())
        logger.info("插件启动成功，开始后台配置更新")
    
    def done(self):
        """插件停止时执行"""
        # 停止后台配置更新任务
        if self.update_task:
            self.update_task.cancel()
        # 关闭aiohttp会话
        asyncio.create_task(self.config_manager.close())
        logger.info("插件停止，清理资源")

addons = [
    CaptureAddon()
]
