from rest_framework import permissions


class IsAdmin(permissions.BasePermission):
    """系统管理员权限"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'admin'


class IsDormManager(permissions.BasePermission):
    """宿舍管理员权限"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'dorm_manager'


class IsTeacher(permissions.BasePermission):
    """班主任权限"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'teacher'


class IsStudent(permissions.BasePermission):
    """学生权限"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'student'


class IsAdminOrDormManager(permissions.BasePermission):
    """管理员或宿管员权限"""
    def has_permission(self, request, view):
        return (request.user and request.user.is_authenticated and 
                request.user.role in ['admin', 'dorm_manager'])


class IsAdminOrTeacher(permissions.BasePermission):
    """管理员或班主任权限"""
    def has_permission(self, request, view):
        return (request.user and request.user.is_authenticated and 
                request.user.role in ['admin', 'teacher'])


class IsOwnerOrAdmin(permissions.BasePermission):
    """对象所有者或管理员权限"""
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'admin':
            return True
        
        # 检查对象是否有user属性
        if hasattr(obj, 'user'):
            return obj.user == request.user
        
        # 检查对象是否有student属性
        if hasattr(obj, 'student'):
            return obj.student.user == request.user
        
        return False
