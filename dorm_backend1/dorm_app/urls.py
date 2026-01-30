from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    CustomTokenObtainPairView,
    UserViewSet, GradeViewSet, ClassViewSet, StudentViewSet,
    BuildingViewSet, RoomViewSet, BedViewSet, BedAssignmentViewSet,
    AttendanceCheckViewSet, AttendanceRecordViewSet, HygieneScoreViewSet,
    ViolationRecordViewSet, ItemViewSet, RepairRequestViewSet,
    ApplicationViewSet, NotificationViewSet, OperationLogViewSet,
    SystemConfigViewSet, StatisticsViewSet,
    upload_file
)

router = DefaultRouter()
router.register(r'users', UserViewSet)
router.register(r'grades', GradeViewSet)
router.register(r'classes', ClassViewSet)
router.register(r'students', StudentViewSet)
router.register(r'buildings', BuildingViewSet)
router.register(r'rooms', RoomViewSet)
router.register(r'beds', BedViewSet)
router.register(r'bed-assignments', BedAssignmentViewSet)
router.register(r'attendance-checks', AttendanceCheckViewSet)
router.register(r'attendance-records', AttendanceRecordViewSet)
router.register(r'hygiene-scores', HygieneScoreViewSet)
router.register(r'violations', ViolationRecordViewSet)
router.register(r'items', ItemViewSet)
router.register(r'repairs', RepairRequestViewSet)
router.register(r'applications', ApplicationViewSet)
router.register(r'notifications', NotificationViewSet)
router.register(r'operation-logs', OperationLogViewSet)
router.register(r'system-configs', SystemConfigViewSet)
router.register(r'statistics', StatisticsViewSet, basename='statistics')

urlpatterns = [
    # JWT认证
    path('auth/login/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # 通用上传接口
    path('upload/', upload_file, name='upload_file'),
    
    # API路由
    path('', include(router.urls)),
]
