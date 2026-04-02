import json
from rest_framework import serializers
from .models import CaptureTask, SavedRequest, InterceptRule, WeakNetworkConfig
from django.contrib.auth.models import User


class JSONCharField(serializers.CharField):
    """自定义 CharField，支持接收 dict/list 并自动转为 JSON 字符串"""

    def to_internal_value(self, data):
        if data is None:
            return None
        if isinstance(data, (dict, list)):
            return json.dumps(data)
        return super().to_internal_value(data)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']

class CaptureTaskSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    port = serializers.IntegerField(read_only=True)
    status = serializers.CharField(read_only=True)

    class Meta:
        model = CaptureTask
        fields = ['id', 'user', 'name', 'port', 'status', 'created_at', 'updated_at']

class SavedRequestSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    task = CaptureTaskSerializer(read_only=True)
    task_id = serializers.IntegerField(write_only=True, required=False)

    class Meta:
        model = SavedRequest
        fields = ['id', 'user', 'task', 'task_id', 'name', 'request_url', 'request_method', 'request_headers', 'request_body', 'response_status', 'response_headers', 'response_body', 'created_at']

    def create(self, validated_data):
        task_id = validated_data.pop('task_id', None)
        if task_id:
            validated_data['task'] = CaptureTask.objects.get(id=task_id)
        return super().create(validated_data)

class InterceptRuleSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    conditions = JSONCharField(required=False, allow_blank=True, allow_null=True, default='{}')
    actions = JSONCharField(required=False, allow_blank=True, allow_null=True, default='[]')

    class Meta:
        model = InterceptRule
        fields = ['id', 'user', 'name', 'conditions', 'actions', 'is_active', 'created_at']

    def _to_json_string(self, value):
        """Convert value to JSON string if it's not already a string"""
        if isinstance(value, str):
            return value
        return json.dumps(value)

    def validate(self, attrs):
        """Override validate to handle both JSON strings and parsed objects"""
        from .rule_validator import validate_rule_json, RuleValidationError

        # Get conditions and actions (already converted to strings by JSONCharField)
        conditions_str = attrs.get('conditions') or '{}'
        actions_str = attrs.get('actions') or '[]'

        # Validate using rule_validator
        is_valid, errors = validate_rule_json(conditions_str, actions_str)

        if not is_valid:
            raise serializers.ValidationError({
                'conditions': 'Invalid conditions structure',
                'errors': errors
            })

        return attrs

class WeakNetworkConfigSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = WeakNetworkConfig
        fields = ['id', 'user', 'loss_rate', 'delay_ms', 'upload_speed', 'download_speed', 'is_active', 'created_at']
