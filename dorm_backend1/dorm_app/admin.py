from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    User, Grade, Class, Student, Building, Room, Bed, BedAssignment,
    AttendanceCheck, AttendanceRecord, HygieneScore, ViolationRecord,
    Item, RepairRequest, Application, Notification, OperationLog, SystemConfig
)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'role', 'is_active_account', 'created_at']
    list_filter = ['role', 'is_active_account', 'created_at']
    search_fields = ['username', 'email', 'phone']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('额外信息', {'fields': ('role', 'phone', 'id_card', 'avatar', 'is_active_account')}),
    )


@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'created_at']
    search_fields = ['name', 'code']


@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'grade', 'teacher', 'created_at']
    list_filter = ['grade']
    search_fields = ['name', 'code']


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['student_id', 'user', 'gender', 'class_info', 'created_at']
    list_filter = ['gender', 'class_info']
    search_fields = ['student_id', 'user__username']


@admin.register(Building)
class BuildingAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'gender', 'floor_count', 'manager', 'created_at']
    list_filter = ['gender']
    search_fields = ['name', 'code']


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['room_number', 'building', 'floor', 'bed_count', 'created_at']
    list_filter = ['building', 'floor']
    search_fields = ['room_number']


@admin.register(Bed)
class BedAdmin(admin.ModelAdmin):
    list_display = ['bed_number', 'room', 'created_at']
    search_fields = ['bed_number']


@admin.register(BedAssignment)
class BedAssignmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'bed', 'status', 'start_date', 'end_date', 'created_at']
    list_filter = ['status', 'start_date']
    search_fields = ['student__student_id', 'student__user__username']


@admin.register(AttendanceCheck)
class AttendanceCheckAdmin(admin.ModelAdmin):
    list_display = ['title', 'check_type', 'check_date', 'check_time', 'created_by', 'created_at']
    list_filter = ['check_type', 'check_date']
    search_fields = ['title']


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ['attendance_check', 'student', 'status', 'recorded_by', 'created_at']
    list_filter = ['status', 'attendance_check__check_date']
    search_fields = ['student__student_id', 'student__user__username']


@admin.register(HygieneScore)
class HygieneScoreAdmin(admin.ModelAdmin):
    list_display = ['room', 'score', 'check_date', 'scored_by', 'created_at']
    list_filter = ['check_date']
    search_fields = ['room__room_number']


@admin.register(ViolationRecord)
class ViolationRecordAdmin(admin.ModelAdmin):
    list_display = ['student', 'violation_type', 'violation_date', 'process_status', 'recorded_by', 'created_at']
    list_filter = ['violation_type', 'process_status', 'violation_date']
    search_fields = ['student__student_id', 'student__user__username']


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'item_type', 'room', 'quantity', 'status', 'created_at']
    list_filter = ['item_type', 'status']
    search_fields = ['name', 'room__room_number']


@admin.register(RepairRequest)
class RepairRequestAdmin(admin.ModelAdmin):
    list_display = ['request_number', 'student', 'room', 'repair_type', 'status', 'created_at']
    list_filter = ['repair_type', 'status', 'created_at']
    search_fields = ['request_number', 'student__student_id']


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ['application_number', 'student', 'application_type', 'status', 'created_at']
    list_filter = ['application_type', 'status', 'created_at']
    search_fields = ['application_number', 'student__student_id']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['recipient', 'notification_type', 'title', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read', 'created_at']
    search_fields = ['recipient__username', 'title']


@admin.register(OperationLog)
class OperationLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'operation', 'module', 'is_success', 'created_at']
    list_filter = ['is_success', 'module', 'created_at']
    search_fields = ['user__username', 'operation']


@admin.register(SystemConfig)
class SystemConfigAdmin(admin.ModelAdmin):
    list_display = ['config_key', 'config_value', 'description', 'updated_at']
    search_fields = ['config_key', 'description']
