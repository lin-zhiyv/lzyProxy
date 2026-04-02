from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import UserViewSet, CaptureTaskViewSet, SavedRequestViewSet, InterceptRuleViewSet, WeakNetworkConfigViewSet

router = DefaultRouter()
router.register(r'users', UserViewSet)
router.register(r'tasks', CaptureTaskViewSet)
router.register(r'requests', SavedRequestViewSet)
router.register(r'rules', InterceptRuleViewSet)
router.register(r'weak-network', WeakNetworkConfigViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
