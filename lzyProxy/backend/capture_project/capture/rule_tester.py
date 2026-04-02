"""
规则测试器 - 测试规则是否匹配模拟请求，并执行规则动作
"""

import json
import re
import time


class RuleTester:
    """规则测试引擎"""

    def __init__(self):
        pass

    def test_rule(self, rule, test_request):
        """
        测试规则是否匹配
        :param rule: InterceptRule 对象或字典
        :param test_request: 测试请求数据
        :return: (is_matched, matched_actions, error)
        """
        try:
            # 解析条件
            conditions = rule.get('conditions') if isinstance(rule, dict) else rule.conditions
            if isinstance(conditions, str):
                conditions = json.loads(conditions)

            # 解析动作
            actions = rule.get('actions') if isinstance(rule, dict) else rule.actions
            if isinstance(actions, str):
                actions = json.loads(actions)

            # 构建 flow 数据结构
            flow_data = self._build_flow_data(test_request)

            # 评估条件
            is_matched = self.evaluate_conditions(conditions, flow_data)

            if is_matched:
                return True, actions, None
            return False, [], None

        except Exception as e:
            return False, [], str(e)

    def execute_rule(self, rule, flow_data):
        """
        执行规则动作
        :param rule: 规则对象或字典
        :param flow_data: flow 数据结构
        :return: (executed_actions, error)
        """
        try:
            actions = rule.get('actions') if isinstance(rule, dict) else rule.actions
            if isinstance(actions, str):
                actions = json.loads(actions)

            executor = ActionExecutor()
            executed = []

            for action in actions:
                result = executor.execute(action, flow_data)
                executed.append(result)

            return executed, None

        except Exception as e:
            return [], str(e)

    def simulate_request(self, request_data, rules):
        """
        模拟请求处理
        :param request_data: 请求数据
        :param rules: 规则列表
        :return: (matched_rules, executed_actions, error)
        """
        try:
            flow_data = self._build_flow_data(request_data)
            matched_rules = []
            all_executed_actions = []

            for rule in rules:
                if not rule.get('is_active', True):
                    continue

                conditions = rule.get('conditions')
                if isinstance(conditions, str):
                    conditions = json.loads(conditions)

                if self.evaluate_conditions(conditions, flow_data):
                    matched_rules.append(rule)
                    actions = rule.get('actions')
                    if isinstance(actions, str):
                        actions = json.loads(actions)

                    executor = ActionExecutor()
                    for action in actions:
                        result = executor.execute(action, flow_data)
                        all_executed_actions.append(result)

            return matched_rules, all_executed_actions, None

        except Exception as e:
            return [], [], str(e)

    def _build_flow_data(self, request_data):
        """
        构建 flow 数据结构
        """
        return {
            'request': {
                'url': request_data.get('url', ''),
                'method': request_data.get('method', 'GET'),
                'headers': request_data.get('headers', {}),
                'body': request_data.get('body'),
                'query': self._parse_query(request_data.get('url', '')),
            },
            'response': {
                'status_code': request_data.get('status_code', 200),
                'headers': request_data.get('response_headers', {}),
                'body': request_data.get('response_body'),
            }
        }

    def _parse_query(self, url):
        """解析 URL 查询参数"""
        try:
            from urllib.parse import urlparse, parse_qs
            parsed = urlparse(url)
            return parse_qs(parsed.query)
        except Exception:
            return {}

    def evaluate_conditions(self, conditions, flow_data):
        """
        递归评估嵌套条件
        :param conditions: 条件节点
        :param flow_data: flow 数据
        :return: bool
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
        """
        评估逻辑节点
        """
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

        return False

    def _evaluate_condition(self, condition, flow_data):
        """
        评估单个条件
        """
        field = condition.get('field', '')
        operator = condition.get('operator', '')
        expected_value = condition.get('value')

        # 获取字段值
        field_value = self._get_field_value(field, flow_data)

        # 根据操作符评估
        return self._compare_values(field_value, operator, expected_value)

    def _evaluate_simple_condition(self, condition, flow_data):
        """
        评估简单条件（兼容旧格式）
        """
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
        """
        获取字段值
        :param field: 字段路径，如 request.url, response.status_code
        :param flow_data: flow 数据
        """
        parts = field.split('.')
        current = flow_data

        for part in parts:
            if isinstance(current, dict):
                current = current.get(part)
            else:
                return None

        return current

    def _compare_values(self, field_value, operator, expected_value):
        """
        比较值
        """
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

    def execute(self, action, flow_data):
        """
        执行单个动作
        :param action: 动作对象
        :param flow_data: flow 数据
        :return: 执行结果
        """
        action_type = action.get('type')

        if action_type == 'pass':
            return self.execute_pass(action, flow_data)
        elif action_type == 'block':
            return self.execute_block(action, flow_data)
        elif action_type == 'delay':
            return self.execute_delay(action, flow_data)
        elif action_type == 'set_header':
            return self.execute_set_header(action, flow_data)
        elif action_type == 'add_header':
            return self.execute_add_header(action, flow_data)
        elif action_type == 'delete_header':
            return self.execute_delete_header(action, flow_data)
        elif action_type == 'set_body':
            return self.execute_set_body(action, flow_data)
        elif action_type == 'replace':
            return self.execute_replace(action, flow_data)
        elif action_type == 'set_query_param':
            return self.execute_set_query_param(action, flow_data)
        elif action_type == 'add_query_param':
            return self.execute_add_query_param(action, flow_data)
        elif action_type == 'delete_query_param':
            return self.execute_delete_query_param(action, flow_data)
        elif action_type == 'set_status_code':
            return self.execute_set_status_code(action, flow_data)
        else:
            return {
                'action': action,
                'success': False,
                'message': f'Unknown action type: {action_type}'
            }

    def execute_pass(self, action, flow_data):
        """放行"""
        return {
            'action': action,
            'success': True,
            'message': 'Request passed through',
            'flow_modified': False
        }

    def execute_block(self, action, flow_data):
        """阻断请求/响应"""
        return {
            'action': action,
            'success': True,
            'message': 'Request/response blocked',
            'flow_modified': True,
            'blocked': True
        }

    def execute_delay(self, action, flow_data):
        """延迟"""
        milliseconds = action.get('milliseconds', 0)
        time.sleep(milliseconds / 1000)
        return {
            'action': action,
            'success': True,
            'message': f'Delayed {milliseconds}ms',
            'flow_modified': False,
            'delay_ms': milliseconds
        }

    def execute_set_header(self, action, flow_data):
        """设置请求头"""
        key = action.get('key')
        value = action.get('value')
        target = action.get('target', 'request')  # request 或 response

        if target == 'request':
            flow_data['request']['headers'][key] = value
        else:
            flow_data['response']['headers'][key] = value

        return {
            'action': action,
            'success': True,
            'message': f'Header set: {key}={value}',
            'flow_modified': True
        }

    def execute_add_header(self, action, flow_data):
        """添加请求头"""
        return self.execute_set_header(action, flow_data)

    def execute_delete_header(self, action, flow_data):
        """删除请求头"""
        key = action.get('key')
        target = action.get('target', 'request')

        if target == 'request':
            if key in flow_data['request']['headers']:
                del flow_data['request']['headers'][key]
        else:
            if key in flow_data['response']['headers']:
                del flow_data['response']['headers'][key]

        return {
            'action': action,
            'success': True,
            'message': f'Header deleted: {key}',
            'flow_modified': True
        }

    def execute_set_body(self, action, flow_data):
        """设置请求体/响应体"""
        value = action.get('value')
        target = action.get('target', 'request')

        if target == 'request':
            flow_data['request']['body'] = value
        else:
            flow_data['response']['body'] = value

        return {
            'action': action,
            'success': True,
            'message': f'Body set on {target}',
            'flow_modified': True
        }

    def execute_replace(self, action, flow_data):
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
            content = flow_data['request'].get(target_field, '')
        else:
            content = flow_data['response'].get(target_field, '')

        # 执行替换
        if isinstance(content, str):
            new_content = content.replace(pattern, replacement)
        elif isinstance(content, dict):
            # 如果是 JSON，转换为字符串替换后再解析
            content_str = json.dumps(content)
            new_content = json.loads(content_str.replace(pattern, replacement))
        else:
            new_content = content

        # 设置回去
        if target_type == 'request':
            flow_data['request'][target_field] = new_content
        else:
            flow_data['response'][target_field] = new_content

        return {
            'action': action,
            'success': True,
            'message': f'Replaced pattern in {target}',
            'flow_modified': True
        }

    def execute_set_query_param(self, action, flow_data):
        """设置查询参数"""
        key = action.get('key')
        value = action.get('value')

        url = flow_data['request']['url']
        try:
            from urllib.parse import urlparse, urlencode, parse_qs, urlunparse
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
            flow_data['request']['url'] = new_url
        except Exception:
            return {
                'action': action,
                'success': False,
                'message': 'Failed to set query param'
            }

        return {
            'action': action,
            'success': True,
            'message': f'Query param set: {key}={value}',
            'flow_modified': True
        }

    def execute_add_query_param(self, action, flow_data):
        """添加查询参数"""
        return self.execute_set_query_param(action, flow_data)

    def execute_delete_query_param(self, action, flow_data):
        """删除查询参数"""
        key = action.get('key')

        url = flow_data['request']['url']
        try:
            from urllib.parse import urlparse, urlencode, parse_qs, urlunparse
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
            flow_data['request']['url'] = new_url
        except Exception:
            return {
                'action': action,
                'success': False,
                'message': 'Failed to delete query param'
            }

        return {
            'action': action,
            'success': True,
            'message': f'Query param deleted: {key}',
            'flow_modified': True
        }

    def execute_set_status_code(self, action, flow_data):
        """设置响应状态码"""
        value = action.get('value')
        flow_data['response']['status_code'] = value

        return {
            'action': action,
            'success': True,
            'message': f'Status code set to {value}',
            'flow_modified': True
        }
