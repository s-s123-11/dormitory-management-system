from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    User, Grade, Class, Student, Building, Room, Bed, BedAssignment,
    AttendanceCheck, AttendanceRecord, HygieneScore, ViolationRecord,
    Item, RepairRequest, Application, Notification, OperationLog, SystemConfig
)

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """用户序列化器"""
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'role', 'role_display',
                 'phone', 'id_card', 'avatar', 'is_active_account', 'created_at', 'updated_at']
        read_only_fields = ['id', 'username', 'created_at', 'updated_at']  # username 不能修改
        extra_kwargs = {'password': {'write_only': True}}


class UserCreateSerializer(serializers.ModelSerializer):
    """用户创建序列化器"""
    password = serializers.CharField(write_only=True, required=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True, required=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password_confirm', 'first_name', 
                 'last_name', 'role', 'phone', 'id_card']
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({"password": "两次密码不一致"})
        attrs.pop('password_confirm')
        return attrs
    
    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user


class GradeSerializer(serializers.ModelSerializer):
    """年级序列化器"""
    class Meta:
        model = Grade
        fields = '__all__'


class ClassSerializer(serializers.ModelSerializer):
    """班级序列化器"""
    grade_name = serializers.CharField(source='grade.name', read_only=True)
    teacher_name = serializers.CharField(source='teacher.username', read_only=True)
    student_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Class
        fields = '__all__'
    
    def get_student_count(self, obj):
        return obj.students.count()


class StudentSerializer(serializers.ModelSerializer):
    """学生序列化器"""
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.CharField(source='user.email', read_only=True)
    phone = serializers.CharField(source='user.phone', read_only=True)
    class_name = serializers.CharField(source='class_info.name', read_only=True)
    grade_name = serializers.CharField(source='class_info.grade.name', read_only=True)
    gender_display = serializers.CharField(source='get_gender_display', read_only=True)
    room_id = serializers.SerializerMethodField()
    room_number = serializers.SerializerMethodField()
    building_name = serializers.SerializerMethodField()
    bed_assignment = serializers.SerializerMethodField()
    
    class Meta:
        model = Student
        fields = '__all__'
        read_only_fields = ['user', 'student_id', 'created_at', 'updated_at']  # 用户和学号不能修改
    
    def get_room_id(self, obj):
        """获取学生所在房间ID"""
        try:
            assignment = obj.bed_assignments.filter(status='occupied').first()
            return assignment.bed.room.id if assignment else None
        except Exception as e:
            return None
    
    def get_room_number(self, obj):
        """获取房间号"""
        try:
            assignment = obj.bed_assignments.filter(status='occupied').first()
            return assignment.bed.room.room_number if assignment else None
        except Exception as e:
            return None
    
    def get_building_name(self, obj):
        """获取宿舍楼名称"""
        try:
            assignment = obj.bed_assignments.filter(status='occupied').first()
            return assignment.bed.room.building.name if assignment else None
        except Exception as e:
            return None
    
    def get_bed_assignment(self, obj):
        """获取床位分配信息"""
        try:
            assignment = obj.bed_assignments.filter(status='occupied').first()
            if assignment:
                return {
                    'id': assignment.id,
                    'bed_number': assignment.bed.bed_number,
                    'room_number': assignment.bed.room.room_number,
                    'building_name': assignment.bed.room.building.name,
                    'start_date': assignment.start_date,
                    'end_date': assignment.end_date,
                    'status': assignment.status,
                    'status_display': assignment.get_status_display()
                }
            return None
        except Exception as e:
            return None


class StudentCreateSerializer(serializers.ModelSerializer):
    """学生创建序列化器"""
    username = serializers.CharField(write_only=True)
    password = serializers.CharField(write_only=True, min_length=8)
    email = serializers.EmailField(write_only=True, required=False)
    phone = serializers.CharField(write_only=True, required=False)
    
    class Meta:
        model = Student
        fields = ['id', 'username', 'password', 'email', 'phone', 'student_id', 
                 'gender', 'class_info', 'emergency_contact', 'emergency_phone',
                 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate(self, attrs):
        username = attrs.get('username', '').strip()
        student_id = attrs.get('student_id', '').strip()
        
        # 检查用户名是否已存在
        if User.objects.filter(username=username).exists():
            raise serializers.ValidationError({'username': '该用户名已存在'})
        
        # 检查学号是否已存在
        if Student.objects.filter(student_id=student_id).exists():
            raise serializers.ValidationError({'student_id': '该学号已存在'})
        
        return attrs
    
    def create(self, validated_data):
        username = validated_data.pop('username').strip()  # 去除前后空格
        password = validated_data.pop('password')
        email = validated_data.pop('email', '').strip()
        phone = validated_data.pop('phone', '').strip()
        
        user_data = {
            'username': username,
            'password': password,
            'email': email,
            'phone': phone,
            'role': 'student'
        }
        user = User.objects.create_user(**user_data)
        student = Student.objects.create(user=user, **validated_data)
        return student


class BuildingSerializer(serializers.ModelSerializer):
    """宿舍楼序列化器"""
    gender_display = serializers.CharField(source='get_gender_display', read_only=True)
    manager_name = serializers.CharField(source='manager.username', read_only=True)
    room_count = serializers.SerializerMethodField()
    grade_name = serializers.CharField(source='grade.name', read_only=True)
    
    class Meta:
        model = Building
        fields = '__all__'
        extra_kwargs = {
            'grade': {'required': False}  # grade字段不是必需的
        }
    
    def get_room_count(self, obj):
        return obj.rooms.count()


class RoomSerializer(serializers.ModelSerializer):
    """宿舍房间序列化器"""
    building_name = serializers.CharField(source='building.name', read_only=True)
    building_code = serializers.CharField(source='building.code', read_only=True)
    # 使用 annotated_available_beds 来获取注解计算的可用床位数
    available_beds = serializers.IntegerField(source='annotated_available_beds', read_only=True)
    
    class Meta:
        model = Room
        fields = '__all__'


class BedSerializer(serializers.ModelSerializer):
    """床位序列化器"""
    room_number = serializers.CharField(source='room.room_number', read_only=True)
    building_name = serializers.CharField(source='room.building.name', read_only=True)
    
    class Meta:
        model = Bed
        fields = '__all__'


class BedAssignmentSerializer(serializers.ModelSerializer):
    """床位分配序列化器"""
    student_name = serializers.CharField(source='student.user.username', read_only=True)
    student_id = serializers.CharField(source='student.student_id', read_only=True)
    bed_info = serializers.CharField(source='bed.__str__', read_only=True)
    room_number = serializers.CharField(source='bed.room.room_number', read_only=True)
    building_name = serializers.CharField(source='bed.room.building.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = BedAssignment
        fields = '__all__'
    
    def validate(self, attrs):
        student = attrs.get('student')
        status = attrs.get('status', 'occupied')
        
        # 检查学生是否已经有占用状态的床位
        if status == 'occupied' and student:
            from .models import BedAssignment
            existing_assignment = BedAssignment.objects.filter(
                student=student,
                status='occupied'
            ).exists()
            
            if existing_assignment:
                raise serializers.ValidationError({'student': '该学生已经分配了一个床位，不能重复分配'})
        
        return attrs


class AttendanceCheckSerializer(serializers.ModelSerializer):
    """查寝任务序列化器"""
    check_type_display = serializers.CharField(source='get_check_type_display', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    building_names = serializers.SerializerMethodField()
    record_count = serializers.SerializerMethodField()
    
    class Meta:
        model = AttendanceCheck
        fields = '__all__'
    
    def get_building_names(self, obj):
        return [b.name for b in obj.buildings.all()]
    
    def get_record_count(self, obj):
        return obj.records.count()


class AttendanceRecordSerializer(serializers.ModelSerializer):
    """查寝记录序列化器"""
    check_title = serializers.CharField(source='attendance_check.title', read_only=True)
    check_date = serializers.DateField(source='attendance_check.check_date', read_only=True)
    student_name = serializers.CharField(source='student.user.username', read_only=True)
    student_id = serializers.CharField(source='student.student_id', read_only=True)
    class_name = serializers.CharField(source='student.class_info.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    recorded_by_name = serializers.CharField(source='recorded_by.username', read_only=True)
    
    class Meta:
        model = AttendanceRecord
        fields = '__all__'


class HygieneScoreSerializer(serializers.ModelSerializer):
    """卫生评分序列化器"""
    room_number = serializers.CharField(source='room.room_number', read_only=True)
    building_name = serializers.CharField(source='room.building.name', read_only=True)
    room_info = serializers.SerializerMethodField(read_only=True)
    scored_by_name = serializers.CharField(source='scored_by.username', read_only=True)
    
    class Meta:
        model = HygieneScore
        fields = '__all__'
    
    def get_room_info(self, obj):
        """获取房间完整信息"""
        return f"{obj.room.building.name} - {obj.room.room_number}"


class ViolationRecordSerializer(serializers.ModelSerializer):
    """违规记录序列化器"""
    student_name = serializers.CharField(source='student.user.username', read_only=True)
    student_id = serializers.CharField(source='student.student_id', read_only=True)
    class_name = serializers.CharField(source='student.class_info.name', read_only=True)
    violation_type_display = serializers.CharField(source='get_violation_type_display', read_only=True)
    process_status_display = serializers.CharField(source='get_process_status_display', read_only=True)
    recorded_by_name = serializers.CharField(source='recorded_by.username', read_only=True)
    
    class Meta:
        model = ViolationRecord
        fields = '__all__'


class ItemSerializer(serializers.ModelSerializer):
    """宿舍物品序列化器"""
    room_number = serializers.CharField(source='room.room_number', read_only=True)
    building_name = serializers.CharField(source='room.building.name', read_only=True)
    item_type_display = serializers.CharField(source='get_item_type_display', read_only=True)
    
    class Meta:
        model = Item
        fields = '__all__'


class RepairRequestSerializer(serializers.ModelSerializer):
    """报修申请序列化器"""
    request_number = serializers.CharField(read_only=True)
    student_name = serializers.CharField(source='student.user.username', read_only=True)
    student_id = serializers.CharField(source='student.student_id', read_only=True)
    room_number = serializers.CharField(source='room.room_number', read_only=True)
    building_name = serializers.CharField(source='room.building.name', read_only=True)
    repair_type_display = serializers.CharField(source='get_repair_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    processed_by_name = serializers.CharField(source='processed_by.username', read_only=True)
    
    class Meta:
        model = RepairRequest
        fields = '__all__'


class ApplicationSerializer(serializers.ModelSerializer):
    """住宿申请序列化器"""
    application_number = serializers.CharField(read_only=True)
    student_name = serializers.CharField(source='student.user.username', read_only=True)
    student_id = serializers.CharField(source='student.student_id', read_only=True)
    class_name = serializers.CharField(source='student.class_info.name', read_only=True)
    application_type_display = serializers.CharField(source='get_application_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    reviewed_by_name = serializers.CharField(source='reviewed_by.username', read_only=True)
    
    class Meta:
        model = Application
        fields = '__all__'


class NotificationSerializer(serializers.ModelSerializer):
    """消息通知序列化器"""
    recipient_name = serializers.CharField(source='recipient.username', read_only=True)
    notification_type_display = serializers.CharField(source='get_notification_type_display', read_only=True)
    
    class Meta:
        model = Notification
        fields = '__all__'


class OperationLogSerializer(serializers.ModelSerializer):
    """操作日志序列化器"""
    username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = OperationLog
        fields = '__all__'


class SystemConfigSerializer(serializers.ModelSerializer):
    """系统配置序列化器"""
    class Meta:
        model = SystemConfig
        fields = '__all__'


# 统计相关序列化器
class DormStatisticsSerializer(serializers.Serializer):
    """宿舍统计序列化器"""
    total_students = serializers.IntegerField()
    total_rooms = serializers.IntegerField()
    total_beds = serializers.IntegerField()
    occupied_beds = serializers.IntegerField()
    available_beds = serializers.IntegerField()
    occupancy_rate = serializers.FloatField()


class ClassStatisticsSerializer(serializers.Serializer):
    """班级统计序列化器"""
    class_id = serializers.IntegerField()
    class_name = serializers.CharField()
    total_students = serializers.IntegerField()
    dorm_students = serializers.IntegerField()
    dorm_rate = serializers.FloatField()
    violation_count = serializers.IntegerField()
