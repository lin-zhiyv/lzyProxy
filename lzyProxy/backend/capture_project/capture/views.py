from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from rest_framework_simplejwt.tokens import RefreshToken
from .models import CaptureTask, SavedRequest, InterceptRule, WeakNetworkConfig
from .serializers import UserSerializer, CaptureTaskSerializer, SavedRequestSerializer, InterceptRuleSerializer, WeakNetworkConfigSerializer
from .rule_validator import validate_rule_json
from .rule_tester import RuleTester
import random
import subprocess
import os
import signal
import requests
import json
import logging

logger = logging.getLogger('capture')

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = []  # 允许未认证访问登录/注册端点

    @action(detail=False, methods=['post'])
    def register(self, request):
        logger.info(f"User registration attempt - username: {request.data.get('username')}, email: {request.data.get('email')}")
        username = request.data.get('username')
        email = request.data.get('email')
        password = request.data.get('password')

        if not username or not email or not password:
            logger.warning(f"Registration failed - missing fields: username={bool(username)}, email={bool(email)}, password={bool(password)}")
            return Response({'error': 'Please provide username, email, and password'}, status=status.HTTP_400_BAD_REQUEST)

        if User.objects.filter(username=username).exists():
            logger.warning(f"Registration failed - username already exists: {username}")
            return Response({'error': 'Username already exists'}, status=status.HTTP_400_BAD_REQUEST)

        if User.objects.filter(email=email).exists():
            logger.warning(f"Registration failed - email already exists: {email}")
            return Response({'error': 'Email already exists'}, status=status.HTTP_400_BAD_REQUEST)

        user = User.objects.create_user(username=username, email=email, password=password)
        refresh = RefreshToken.for_user(user)
        logger.info(f"User registered successfully - user_id: {user.id}, username: {username}")
        return Response({
            'user': UserSerializer(user).data,
            'token': str(refresh.access_token),
            'refresh': str(refresh),
        }, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['post'])
    def login(self, request):
        username = request.data.get('username')
        logger.info(f"Login attempt - username: {username}")
        password = request.data.get('password')

        user = authenticate(username=username, password=password)
        if user is not None:
            refresh = RefreshToken.for_user(user)
            logger.info(f"Login successful - user_id: {user.id}, username: {username}")
            return Response({
                'user': UserSerializer(user).data,
                'token': str(refresh.access_token),
                'refresh': str(refresh),
            }, status=status.HTTP_200_OK)
        else:
            logger.warning(f"Login failed - invalid credentials for username: {username}")
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
    
    @action(detail=False, methods=['post'])
    def logout(self, request):
        user = request.user.username if request.user.is_authenticated else 'anonymous'
        logout(request)
        logger.info(f"User logged out - username: {user}")
        return Response({'message': 'Logged out successfully'}, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        if request.user.is_authenticated:
            return Response(UserSerializer(request.user).data, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)

class CaptureTaskViewSet(viewsets.ModelViewSet):
    queryset = CaptureTask.objects.all()
    serializer_class = CaptureTaskSerializer
    permission_classes = []

    def get_queryset(self):
        # 临时移除用户过滤，允许未认证访问
        return self.queryset.all()
    
    def perform_create(self, serializer):
        # 分配随机端口
        port = random.randint(8000, 9999)
        # 检查端口是否已被占用
        while CaptureTask.objects.filter(port=port).exists():
            port = random.randint(8000, 9999)
        # 临时不设置用户，允许未认证访问
        task = serializer.save(port=port)
        logger.info(f"Capture task created - task_id: {task.id}, name: {task.name}, port: {port}")

    def perform_destroy(self, instance):
        task_id = instance.id
        task_name = instance.name
        instance.delete()
        logger.info(f"Capture task deleted - task_id: {task_id}, name: {task_name}")
    
    @action(detail=True, methods=['put'])
    def start(self, request, pk=None):
        task = self.get_object()
        logger.info(f"Start task attempt - task_id: {task.id}, task_name: {task.name}, current_status: {task.status}")
        if task.status == 'running':
            logger.warning(f"Start task failed - task already running: task_id: {task.id}")
            return Response({'error': 'Task is already running'}, status=status.HTTP_400_BAD_REQUEST)

        # 启动 mitmproxy 进程
        try:
            # 构建 mitmdump 命令（无界面版本）
            mitmdump_path = 'mitmdump'  # 假设在 PATH 中
            cmd = [
                mitmdump_path,
                '-p', str(task.port),
                '-s', 'G:/py_program/bishe/mitmproxy_plugin/capture_addon.py',
                '--set', f'task_id={task.id}'
            ]
            # 启动进程（Windows 下使用 mitmdump 无界面运行）
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = subprocess.SW_HIDE
            # 设置工作目录为项目根目录
            process = subprocess.Popen(
                cmd,
                startupinfo=startupinfo,
                cwd='G:/py_program/bishe',
                env=os.environ.copy()
            )
            # 保存进程 ID
            task.process_id = process.pid
            task.status = 'running'
            task.save()
            logger.info(f"Task started successfully - task_id: {task.id}, process_id: {process.pid}, port: {task.port}")
            return Response({'message': 'Task started successfully'}, status=status.HTTP_200_OK)
        except Exception as e:
            logger.error(f"Start task failed - task_id: {task.id}, error: {str(e)}")
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['put'])
    def stop(self, request, pk=None):
        task = self.get_object()
        logger.info(f"Stop task attempt - task_id: {task.id}, task_name: {task.name}, current_status: {task.status}")
        if task.status == 'stopped':
            logger.warning(f"Stop task failed - task already stopped: task_id: {task.id}")
            return Response({'error': 'Task is already stopped'}, status=status.HTTP_400_BAD_REQUEST)

        # 停止 mitmproxy 进程
        try:
            if task.process_id:
                # Windows 下使用 subprocess 终止进程
                subprocess.run(['taskkill', '/F', '/PID', str(task.process_id)],
                             capture_output=True, shell=True)
            task.process_id = None
            task.status = 'stopped'
            task.save()
            logger.info(f"Task stopped successfully - task_id: {task.id}")
            return Response({'message': 'Task stopped successfully'}, status=status.HTTP_200_OK)
        except Exception as e:
            logger.error(f"Stop task failed - task_id: {task.id}, error: {str(e)}")
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class SavedRequestViewSet(viewsets.ModelViewSet):
    queryset = SavedRequest.objects.all()
    serializer_class = SavedRequestSerializer
    permission_classes = []

    def get_queryset(self):
        # 临时移除用户过滤，允许未认证访问
        # 按创建时间降序排列（最新的在前）
        return self.queryset.all().order_by('-created_at')

    def perform_create(self, serializer):
        # 临时不设置用户，允许未认证访问
        saved_req = serializer.save()
        logger.info(f"Saved request created - request_id: {saved_req.id}, url: {saved_req.request_url}, method: {saved_req.request_method}")

    def perform_destroy(self, instance):
        request_id = instance.id
        instance.delete()
        logger.info(f"Saved request deleted - request_id: {request_id}")
    
    @action(detail=True, methods=['put'])
    def replay(self, request, pk=None):
        saved_request = self.get_object()
        logger.info(f"Request replay attempt - request_id: {saved_request.id}, method: {saved_request.request_method}, url: {saved_request.request_url}")
        # 实现请求回放逻辑
        try:
            # 解析请求头
            headers = json.loads(saved_request.request_headers)
            # 解析请求体
            data = json.loads(saved_request.request_body) if saved_request.request_body else None
            # 发送请求（禁用SSL验证以处理内网环境）
            response = requests.request(
                method=saved_request.request_method,
                url=saved_request.request_url,
                headers=headers,
                json=data,
                verify=False
            )
            # 构建回放结果
            replay_result = {
                'original_status': saved_request.response_status,
                'replay_status': response.status_code,
                'original_body': saved_request.response_body,
                'replay_body': response.text
            }
            logger.info(f"Request replayed successfully - request_id: {saved_request.id}, original_status: {saved_request.response_status}, replay_status: {response.status_code}")
            return Response({'message': 'Request replayed successfully', 'result': replay_result}, status=status.HTTP_200_OK)
        except Exception as e:
            logger.error(f"Request replay failed - request_id: {saved_request.id}, error: {str(e)}")
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class InterceptRuleViewSet(viewsets.ModelViewSet):
    queryset = InterceptRule.objects.all()
    serializer_class = InterceptRuleSerializer
    permission_classes = []

    def get_queryset(self):
        if self.request.user.is_authenticated:
            return self.queryset.filter(user=self.request.user)
        return self.queryset

    def perform_create(self, serializer):
        if self.request.user.is_authenticated:
            rule = serializer.save(user=self.request.user)
            logger.info(f"Intercept rule created - rule_id: {rule.id}, name: {rule.name}, user: {self.request.user.username}")
        else:
            rule = serializer.save()
            logger.info(f"Intercept rule created - rule_id: {rule.id}, name: {rule.name}, user: anonymous")

    def perform_destroy(self, instance):
        rule_id = instance.id
        rule_name = instance.name
        instance.delete()
        logger.info(f"Intercept rule deleted - rule_id: {rule_id}, name: {rule_name}")

    @action(detail=False, methods=['post'])
    def validate(self, request):
        """
        验证规则 JSON 结构
        POST /api/rules/validate/
        """
        conditions = request.data.get('conditions', '{}')
        actions = request.data.get('actions', '[]')
        logger.debug(f"Rule validate request - conditions: {conditions}, actions: {actions}")

        is_valid, errors = validate_rule_json(conditions, actions)
        logger.debug(f"Rule validate result - valid: {is_valid}, errors: {errors}")

        return Response({
            'valid': is_valid,
            'errors': errors
        }, status=status.HTTP_200_OK)

    @action(detail=False, methods=['post'])
    def test(self, request):
        """
        测试规则是否匹配模拟请求
        POST /api/rules/test/
        """
        test_request = request.data.get('request', {})
        rule_id = request.data.get('rule_id')
        inline_conditions = request.data.get('conditions')
        inline_actions = request.data.get('actions')
        logger.debug(f"Rule test request - rule_id: {rule_id}, test_request: {test_request}")

        tester = RuleTester()

        # 如果提供了 rule_id，从数据库获取规则
        if rule_id:
            try:
                rule = InterceptRule.objects.get(id=rule_id)
            except InterceptRule.DoesNotExist:
                logger.warning(f"Rule test failed - rule not found: rule_id: {rule_id}")
                return Response({'error': 'Rule not found'}, status=status.HTTP_404_NOT_FOUND)

            is_matched, matched_actions, error = tester.test_rule(rule, test_request)
            logger.debug(f"Rule test result (by rule_id) - matched: {is_matched}, matched_actions: {matched_actions}, error: {error}")

            return Response({
                'matched': is_matched,
                'actions': matched_actions,
                'error': error
            }, status=status.HTTP_200_OK)

        # 如果提供了内联规则
        elif inline_conditions and inline_actions:
            inline_rule = {
                'conditions': inline_conditions,
                'actions': inline_actions
            }

            flow_data = tester._build_flow_data(test_request)
            is_matched = tester.evaluate_conditions(
                json.loads(inline_conditions) if isinstance(inline_conditions, str) else inline_conditions,
                flow_data
            )
            logger.debug(f"Rule test result (inline) - matched: {is_matched}")

            return Response({
                'matched': is_matched,
                'actions': json.loads(inline_actions) if isinstance(inline_actions, str) else inline_actions,
                'error': None
            }, status=status.HTTP_200_OK)

        else:
            logger.warning("Rule test failed - missing rule_id or inline conditions/actions")
            return Response({
                'error': 'Please provide rule_id or inline conditions/actions'
            }, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def export(self, request):
        """
        导出所有规则为 JSON
        GET /api/rules/export/
        """
        rules = self.get_queryset()
        serializer = self.get_serializer(rules, many=True)

        # 构建导出格式
        exported = []
        for rule in serializer.data:
            exported.append({
                'name': rule['name'],
                'conditions': rule['conditions'],
                'actions': rule['actions'],
                'is_active': rule['is_active']
            })

        return Response({
            'count': len(exported),
            'rules': exported
        }, status=status.HTTP_200_OK)

    @action(detail=False, methods=['post'])
    def import_rules(self, request):
        """
        导入规则
        POST /api/rules/import/
        """
        rules_data = request.data.get('rules', [])
        overwrite = request.data.get('overwrite', False)

        if not isinstance(rules_data, list):
            return Response({
                'error': 'rules must be an array'
            }, status=status.HTTP_400_BAD_REQUEST)

        imported_count = 0
        failed_count = 0
        errors = []

        for idx, rule_data in enumerate(rules_data):
            try:
                name = rule_data.get('name')
                conditions = rule_data.get('conditions')
                actions = rule_data.get('actions')
                is_active = rule_data.get('is_active', True)

                if not name or not conditions or not actions:
                    failed_count += 1
                    errors.append({
                        'index': idx,
                        'error': 'Missing required fields: name, conditions, actions'
                    })
                    continue

                # 验证规则
                is_valid, validation_errors = validate_rule_json(conditions, actions)
                if not is_valid:
                    failed_count += 1
                    errors.append({
                        'index': idx,
                        'error': 'Invalid rule structure',
                        'details': validation_errors
                    })
                    continue

                # 检查是否已存在同名规则
                existing = InterceptRule.objects.filter(name=name)
                if request.user.is_authenticated:
                    existing = existing.filter(user=request.user)

                if existing.exists():
                    if overwrite:
                        # 更新现有规则
                        existing_rule = existing.first()
                        existing_rule.conditions = conditions
                        existing_rule.actions = actions
                        existing_rule.is_active = is_active
                        existing_rule.save()
                        imported_count += 1
                    else:
                        failed_count += 1
                        errors.append({
                            'index': idx,
                            'error': f'Rule with name "{name}" already exists'
                        })
                        continue
                else:
                    # 创建新规则
                    InterceptRule.objects.create(
                        name=name,
                        conditions=conditions,
                        actions=actions,
                        is_active=is_active,
                        user=request.user if request.user.is_authenticated else None
                    )
                    imported_count += 1

            except Exception as e:
                failed_count += 1
                errors.append({
                    'index': idx,
                    'error': str(e)
                })

        return Response({
            'imported': imported_count,
            'failed': failed_count,
            'errors': errors
        }, status=status.HTTP_200_OK)

class WeakNetworkConfigViewSet(viewsets.ModelViewSet):
    queryset = WeakNetworkConfig.objects.all()
    serializer_class = WeakNetworkConfigSerializer
    permission_classes = []

    def get_queryset(self):
        if self.request.user.is_authenticated:
            return self.queryset.filter(user=self.request.user)
        return self.queryset

    def perform_create(self, serializer):
        if self.request.user.is_authenticated:
            config = serializer.save(user=self.request.user)
            logger.info(f"Weak network config created - config_id: {config.id}, name: {config.name}, user: {self.request.user.username}")
        else:
            config = serializer.save()
            logger.info(f"Weak network config created - config_id: {config.id}, name: {config.name}, user: anonymous")

    def perform_destroy(self, instance):
        config_id = instance.id
        config_name = instance.name
        instance.delete()
        logger.info(f"Weak network config deleted - config_id: {config_id}, name: {config_name}")
