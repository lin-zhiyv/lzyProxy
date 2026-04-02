"""
规则验证器 - 验证条件 和 动作 的 JSON 结构
"""

import json
import re

# 操作符白名单
CONDITION_OPERATORS = {
    'equals',
    'not_equals',
    'contains',
    'not_contains',
    'starts_with',
    'ends_with',
    'regex_match',
    'regex_not_match',
    'greater_than',
    'less_than',
    'exists',
    'not_exists',
}

# 逻辑操作符
LOGIC_OPERATORS = {'and', 'or', 'not', 'single'}

# 条件节点类型
NODE_TYPES = {'logic', 'condition'}

# 动作类型白名单
ACTION_TYPES = {
    'pass',
    'block',
    'delay',
    'set_header',
    'add_header',
    'delete_header',
    'set_body',
    'replace',
    'set_query_param',
    'add_query_param',
    'delete_query_param',
    'set_status_code',
}

# 字段路径支持
FIELD_PATHS = {
    'request.url',
    'request.method',
    'request.headers',
    'request.header.*',
    'request.body',
    'request.query',
    'response.status_code',
    'response.headers',
    'response.header.*',
    'response.body',
}


class RuleValidationError(Exception):
    """规则验证错误"""
    def __init__(self, message, details=None):
        self.message = message
        self.details = details or []
        super().__init__(self.message)


def validate_rule_json(conditions_json, actions_json):
    """
    主验证入口
    :param conditions_json: conditions 字段的 JSON 字符串或已解析的对象
    :param actions_json: actions 字段的 JSON 字符串或已解析的对象
    :return: (is_valid, errors)
    """
    errors = []

    # 解析 conditions
    try:
        if isinstance(conditions_json, str):
            # 处理空字符串或空白字符串
            if conditions_json.strip() == '':
                conditions = {}
            else:
                conditions = json.loads(conditions_json)
        elif isinstance(conditions_json, (dict, list)):
            conditions = conditions_json
        else:
            conditions = json.loads(str(conditions_json))
    except (json.JSONDecodeError, TypeError, ValueError) as e:
        errors.append({
            'field': 'conditions',
            'message': f'Invalid JSON: {str(e)}'
        })
        return False, errors

    # 解析 actions
    try:
        if isinstance(actions_json, str):
            # 处理空字符串或空白字符串
            if actions_json.strip() == '':
                actions = []
            else:
                actions = json.loads(actions_json)
        elif isinstance(actions_json, (dict, list)):
            actions = actions_json
        else:
            actions = json.loads(str(actions_json))
    except (json.JSONDecodeError, TypeError, ValueError) as e:
        errors.append({
            'field': 'actions',
            'message': f'Invalid JSON: {str(e)}'
        })
        return False, errors

    # 验证 conditions 结构
    if conditions is None:
        conditions = {}
    if not isinstance(conditions, dict):
        errors.append({
            'field': 'conditions',
            'message': 'Conditions must be a JSON object'
        })
    else:
        condition_errors = validate_condition(conditions)
        errors.extend(condition_errors)

    # 验证 actions 结构
    if actions is None:
        actions = []
    if not isinstance(actions, list):
        errors.append({
            'field': 'actions',
            'message': 'Actions must be a JSON array'
        })
    else:
        for idx, action in enumerate(actions):
            action_errors = validate_action(action, idx)
            errors.extend(action_errors)

    return len(errors) == 0, errors


def validate_condition(condition):
    """
    验证单个条件节点
    :param condition: 条件节点（可能是 logic 节点或 condition 节点）
    :return: 错误列表
    """
    errors = []

    if not isinstance(condition, dict):
        errors.append({
            'field': 'condition',
            'message': 'Condition must be a JSON object'
        })
        return errors

    # 检查 type 字段
    node_type = condition.get('type')

    if node_type == 'logic':
        errors.extend(validate_logic_node(condition))
    elif node_type == 'condition':
        errors.extend(validate_condition_node(condition))
    elif node_type is None:
        # 兼容旧格式：直接是条件字段
        errors.extend(validate_simple_condition(condition))
    else:
        errors.append({
            'field': 'type',
            'message': f'Unknown type: {node_type}. Must be "logic" or "condition"'
        })

    return errors


def validate_logic_node(node):
    """
    验证逻辑组合节点
    :param node: 逻辑节点
    :return: 错误列表
    """
    errors = []

    operator = node.get('operator', '').lower()
    if operator not in LOGIC_OPERATORS:
        errors.append({
            'field': 'operator',
            'message': f'Invalid logic operator: {operator}. Must be one of: {", ".join(LOGIC_OPERATORS)}'
        })

    # AND/OR 需要 children 数组
    if operator in ('and', 'or'):
        children = node.get('children')
        if not isinstance(children, list):
            errors.append({
                'field': 'children',
                'message': f'Logic operator "{operator}" requires a children array'
            })
        elif len(children) < 2:
            errors.append({
                'field': 'children',
                'message': f'Logic operator "{operator}" requires at least 2 children'
            })
        else:
            for idx, child in enumerate(children):
                child_errors = validate_condition(child)
                for err in child_errors:
                    err['path'] = f'children[{idx}].{err.get("field", "")}'
                errors.extend(child_errors)

    # NOT 需要一个 child
    elif operator == 'not':
        child = node.get('child')
        if child is None:
            errors.append({
                'field': 'child',
                'message': 'Logic operator "not" requires a single child'
            })
        else:
            child_errors = validate_condition(child)
            for err in child_errors:
                err['path'] = f'child.{err.get("field", "")}'
            errors.extend(child_errors)

    # SINGLE 只接受一个子条件（单个条件，不需要逻辑组合）
    elif operator == 'single':
        children = node.get('children')
        if not isinstance(children, list):
            errors.append({
                'field': 'children',
                'message': f'Logic operator "{operator}" requires a children array'
            })
        elif len(children) < 1:
            errors.append({
                'field': 'children',
                'message': f'Logic operator "{operator}" requires at least 1 child'
            })
        elif len(children) > 1:
            errors.append({
                'field': 'children',
                'message': f'Logic operator "{operator}" requires at most 1 child'
            })
        else:
            for idx, child in enumerate(children):
                child_errors = validate_condition(child)
                for err in child_errors:
                    err['path'] = f'children[{idx}].{err.get("field", "")}'
                errors.extend(child_errors)

    return errors


def validate_condition_node(node):
    """
    验证单个条件节点
    :param node: 条件节点
    :return: 错误列表
    """
    errors = []

    field = node.get('field')
    operator = node.get('operator')
    value = node.get('value')

    # 验证 field
    if not field:
        errors.append({
            'field': 'field',
            'message': 'Missing required field: field'
        })
    elif not isinstance(field, str):
        errors.append({
            'field': 'field',
            'message': 'Field must be a string'
        })
    elif not _is_valid_field_path(field):
        errors.append({
            'field': 'field',
            'message': f'Invalid field path: {field}'
        })

    # 验证 operator
    if not operator:
        errors.append({
            'field': 'operator',
            'message': 'Missing required field: operator'
        })
    elif operator not in CONDITION_OPERATORS:
        errors.append({
            'field': 'operator',
            'message': f'Invalid operator: {operator}. Must be one of: {", ".join(CONDITION_OPERATORS)}'
        })

    # exists/not_exists 不需要 value
    if operator in ('exists', 'not_exists'):
        if value is not None:
            errors.append({
                'field': 'value',
                'message': f'Operator "{operator}" should not have a value'
            })
    else:
        if value is None:
            errors.append({
                'field': 'value',
                'message': 'Missing required field: value'
            })

    return errors


def validate_simple_condition(condition):
    """
    验证简单条件格式（兼容旧格式）
    :param condition: 简单条件对象
    :return: 错误列表
    """
    errors = []

    # 允许的简单条件字段
    allowed_fields = {'url', 'method', 'host', 'path'}

    for key, value in condition.items():
        if key not in allowed_fields:
            errors.append({
                'field': key,
                'message': f'Unknown simple condition field: {key}'
            })

    return errors


def validate_action(action, index=0):
    """
    验证单个动作
    :param action: 动作对象
    :param index: 动作索引（用于错误定位）
    :return: 错误列表
    """
    errors = []
    prefix = f'actions[{index}]'

    if not isinstance(action, dict):
        errors.append({
            'field': prefix,
            'message': f'Action must be a JSON object'
        })
        return errors

    action_type = action.get('type')

    # 验证动作类型
    if not action_type:
        errors.append({
            'field': f'{prefix}.type',
            'message': 'Missing required field: type'
        })
    elif action_type not in ACTION_TYPES:
        errors.append({
            'field': f'{prefix}.type',
            'message': f'Invalid action type: {action_type}. Must be one of: {", ".join(ACTION_TYPES)}'
        })

    # 根据动作类型验证必要字段
    if action_type == 'delay':
        milliseconds = action.get('milliseconds')
        if milliseconds is None:
            errors.append({
                'field': f'{prefix}.milliseconds',
                'message': 'Action "delay" requires milliseconds field'
            })
        elif not isinstance(milliseconds, (int, float)) or milliseconds < 0:
            errors.append({
                'field': f'{prefix}.milliseconds',
                'message': 'milliseconds must be a non-negative number'
            })

    elif action_type in ('set_header', 'add_header', 'delete_header'):
        key = action.get('key')
        if action_type != 'delete_header' and not key:
            errors.append({
                'field': f'{prefix}.key',
                'message': f'Action "{action_type}" requires key field'
            })
        if action_type == 'set_header':
            value = action.get('value')
            if value is None:
                errors.append({
                    'field': f'{prefix}.value',
                    'message': 'Action "set_header" requires value field'
                })

    elif action_type == 'replace':
        pattern = action.get('pattern')
        replacement = action.get('replacement')
        target = action.get('target')
        if not pattern:
            errors.append({
                'field': f'{prefix}.pattern',
                'message': 'Action "replace" requires pattern field'
            })
        if replacement is None:
            errors.append({
                'field': f'{prefix}.replacement',
                'message': 'Action "replace" requires replacement field'
            })
        if not target:
            errors.append({
                'field': f'{prefix}.target',
                'message': 'Action "replace" requires target field'
            })

    elif action_type in ('set_body', 'set_status_code', 'set_query_param', 'add_query_param', 'delete_query_param'):
        if not action.get('value') and action.get('value') != 0:
            errors.append({
                'field': f'{prefix}.value',
                'message': f'Action "{action_type}" requires value field'
            })

    return errors


def _is_valid_field_path(field):
    """
    检查字段路径是否合法
    :param field: 字段路径
    :return: 是否合法
    """
    if not field or not isinstance(field, str):
        return False

    # 检查是否包含特殊字符
    if re.search(r'[^\w\s.]', field):
        return False

    # 检查基本格式
    parts = field.split('.')
    if len(parts) < 2:
        return False

    # 检查前缀
    valid_prefixes = ('request', 'response')
    if parts[0] not in valid_prefixes:
        return False

    # 检查后续部分
    valid_fields = ('url', 'method', 'headers', 'body', 'query', 'status_code')
    for part in parts[1:]:
        # 允许通配符如 header.* 或 header.Content-Type
        if part not in valid_fields and not re.match(r'^[a-zA-Z][a-zA-Z0-9_-]*$', part):
            return False

    return True


def validate_regex_pattern(pattern):
    """
    验证正则表达式是否合法
    :param pattern: 正则表达式字符串
    :return: (is_valid, error_message)
    """
    try:
        re.compile(pattern)
        return True, None
    except re.error as e:
        return False, f'Invalid regex pattern: {str(e)}'
