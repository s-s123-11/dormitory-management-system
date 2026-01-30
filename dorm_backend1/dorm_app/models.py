from django.db import models
from django.contrib.auth.models import AbstractUser
from typing import Optional


class User(AbstractUser):
    """用户模型 - 扩展Django默认用户模型"""
    ROLE_CHOICES = [
        ('admin', '系统管理员'),
        ('dorm_manager', '宿舍管理员'),
        ('teacher', '班主任'),
        ('student', '学生'),
    ]
    
    role = models.CharField('角色', max_length=20, choices=ROLE_CHOICES, default='student')
    phone = models.CharField('联系电话', max_length=20, blank=True, null=True)
    id_card = models.CharField('身份证号', max_length=18, blank=True, null=True)
    avatar = models.ImageField('头像', upload_to='avatars/', blank=True, null=True)
    is_active_account = models.BooleanField('账号是否启用', default=True)
    login_attempts = models.IntegerField('登录尝试次数', default=0)
    locked_until = models.DateTimeField('锁定至', blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'users'
        verbose_name = '用户'
        verbose_name_plural = '用户'
        ordering = ['-created_at']
    
    def save(self, *args, **kwargs):
        """保持 is_active 和 is_active_account 同步"""
        # 确保 Django 的 is_active 字段与 is_active_account 保持一致
        self.is_active = self.is_active_account
        super().save(*args, **kwargs)
    
    def __str__(self) -> str:
        return f"{self.username} - {self.get_role_display()}"


class Grade(models.Model):
    """年级模型"""
    name = models.CharField('年级名称', max_length=50)
    code = models.CharField('年级代码', max_length=20, unique=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'grades'
        verbose_name = '年级'
        verbose_name_plural = '年级'
        ordering = ['code']
    
    def __str__(self) -> str:
        return self.name


class Class(models.Model):
    """班级模型"""
    name = models.CharField('班级名称', max_length=50)
    code = models.CharField('班级代码', max_length=20, unique=True)
    grade = models.ForeignKey(Grade, on_delete=models.CASCADE, related_name='classes', verbose_name='年级')
    teacher = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, 
                               related_name='managed_classes', verbose_name='班主任',
                               limit_choices_to={'role': 'teacher'})
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'classes'
        verbose_name = '班级'
        verbose_name_plural = '班级'
        ordering = ['grade', 'code']
    
    def __str__(self) -> str:
        return f"{self.grade.name} - {self.name}"


class Student(models.Model):
    """学生详细信息模型"""
    GENDER_CHOICES = [
        ('M', '男'),
        ('F', '女'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile', verbose_name='用户')
    student_id = models.CharField('学号', max_length=20, unique=True)
    gender = models.CharField('性别', max_length=1, choices=GENDER_CHOICES)
    class_info = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='students', verbose_name='班级')
    emergency_contact = models.CharField('紧急联系人', max_length=50, blank=True, null=True)
    emergency_phone = models.CharField('紧急联系电话', max_length=20, blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'students'
        verbose_name = '学生'
        verbose_name_plural = '学生'
        ordering = ['student_id']
    
    def __str__(self) -> str:
        return f"{self.student_id} - {self.user.username}"


class Building(models.Model):
    """宿舍楼模型"""
    GENDER_CHOICES = [
        ('M', '男生宿舍'),
        ('F', '女生宿舍'),
    ]
    
    name = models.CharField('楼名', max_length=50)
    code = models.CharField('楼号', max_length=20, unique=True)
    gender = models.CharField('性别限制', max_length=1, choices=GENDER_CHOICES)
    grade = models.ForeignKey(Grade, on_delete=models.SET_NULL, null=True, blank=True,
                           related_name='buildings', verbose_name='所属年级',
                           help_text='如果不设置，则为全校共用宿舍楼')
    floor_count = models.IntegerField('楼层数')
    manager = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                               related_name='managed_buildings', verbose_name='管理员',
                               limit_choices_to={'role': 'dorm_manager'})
    description = models.TextField('描述', blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'buildings'
        verbose_name = '宿舍楼'
        verbose_name_plural = '宿舍楼'
        ordering = ['code']
    
    def __str__(self) -> str:
        return f"{self.name} ({self.get_gender_display()})"


class Room(models.Model):
    """宿舍房间模型"""
    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name='rooms', verbose_name='宿舍楼')
    room_number = models.CharField('房间号', max_length=20)
    floor = models.IntegerField('楼层')
    bed_count = models.IntegerField('床位数')
    description = models.TextField('描述', blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'rooms'
        verbose_name = '宿舍房间'
        verbose_name_plural = '宿舍房间'
        ordering = ['building', 'floor', 'room_number']
        unique_together = ['building', 'room_number']
    
    def __str__(self) -> str:
        return f"{self.building.name} - {self.room_number}"
    
    @property
    def available_beds(self) -> int:
        """可用床位数"""
        occupied = self.bed_assignments.filter(status='occupied').count()
        return self.bed_count - occupied


class Bed(models.Model):
    """床位模型"""
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='beds', verbose_name='房间')
    bed_number = models.CharField('床位号', max_length=10)
    description = models.TextField('描述', blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'beds'
        verbose_name = '床位'
        verbose_name_plural = '床位'
        ordering = ['room', 'bed_number']
        unique_together = ['room', 'bed_number']
    
    def __str__(self) -> str:
        return f"{self.room} - {self.bed_number}号床"


class BedAssignment(models.Model):
    """床位分配模型"""
    STATUS_CHOICES = [
        ('occupied', '在住'),
        ('withdrawn', '已退宿'),
        ('suspended', '休学暂停'),
    ]
    
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='bed_assignments', verbose_name='学生')
    bed = models.ForeignKey(Bed, on_delete=models.CASCADE, related_name='bed_assignments', verbose_name='床位')
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='occupied')
    start_date = models.DateField('入住日期')
    end_date = models.DateField('退宿日期', blank=True, null=True)
    reason = models.TextField('分配/调整原因', blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, 
                                  related_name='created_assignments', verbose_name='创建人')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'bed_assignments'
        verbose_name = '床位分配'
        verbose_name_plural = '床位分配'
        ordering = ['-created_at']
    
    def __str__(self) -> str:
        return f"{self.student} - {self.bed} ({self.get_status_display()})"


class AttendanceCheck(models.Model):
    """查寝任务模型"""
    CHECK_TYPE_CHOICES = [
        ('evening', '晚间查寝'),
        ('holiday', '节假日查寝'),
        ('temporary', '临时查寝'),
    ]
    
    title = models.CharField('查寝标题', max_length=100)
    check_type = models.CharField('查寝类型', max_length=20, choices=CHECK_TYPE_CHOICES)
    check_date = models.DateField('查寝日期')
    check_time = models.TimeField('查寝时间')
    buildings = models.ManyToManyField(Building, related_name='attendance_checks', verbose_name='查寝楼栋')
    description = models.TextField('说明', blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,
                                  related_name='created_checks', verbose_name='创建人')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'attendance_checks'
        verbose_name = '查寝任务'
        verbose_name_plural = '查寝任务'
        ordering = ['-check_date', '-check_time']
    
    def __str__(self) -> str:
        return f"{self.title} - {self.check_date}"


class AttendanceRecord(models.Model):
    """查寝记录模型"""
    STATUS_CHOICES = [
        ('present', '到位'),
        ('leave', '请假'),
        ('absent', '缺勤'),
        ('late', '晚归'),
    ]
    
    attendance_check = models.ForeignKey(AttendanceCheck, on_delete=models.CASCADE, 
                            related_name='records', verbose_name='查寝任务')
    student = models.ForeignKey(Student, on_delete=models.CASCADE,
                              related_name='attendance_records', verbose_name='学生')
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES)
    photo = models.ImageField('现场照片', upload_to='attendance/', blank=True, null=True)
    note = models.TextField('备注', blank=True, null=True)
    recorded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,
                                   related_name='recorded_attendances', verbose_name='记录人')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'attendance_records'
        verbose_name = '查寝记录'
        verbose_name_plural = '查寝记录'
        ordering = ['-created_at']
        unique_together = ['attendance_check', 'student']
    
    def __str__(self) -> str:
        return f"{self.attendance_check.title} - {self.student} ({self.get_status_display()})"


class HygieneScore(models.Model):
    """卫生评分模型"""
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='hygiene_scores', verbose_name='房间')
    score = models.DecimalField('分数', max_digits=5, decimal_places=2)
    check_date = models.DateField('检查日期')
    items = models.TextField('评分项目详情', blank=True, null=True, help_text='JSON格式存储各项得分')
    photo = models.ImageField('现场照片', upload_to='hygiene/', blank=True, null=True)
    deduction_reason = models.TextField('扣分原因', blank=True, null=True)
    deduction_evidence_photos = models.ImageField('扣分证据照片', upload_to='hygiene/deduction_evidence/', blank=True, null=True)
    comment = models.TextField('评语', blank=True, null=True)
    scored_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,
                                 related_name='scored_hygiene', verbose_name='评分人')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'hygiene_scores'
        verbose_name = '卫生评分'
        verbose_name_plural = '卫生评分'
        ordering = ['-check_date', '-score']
    
    def __str__(self) -> str:
        return f"{self.room} - {self.check_date} - {self.score}分"


class ViolationRecord(models.Model):
    """违规记录模型"""
    VIOLATION_TYPE_CHOICES = [
        ('late_return', '晚归'),
        ('no_return', '未归'),
        ('pet', '喂养宠物'),
        ('electric', '使用违禁电器'),
        ('smoking', '室内吸烟'),
        ('drunk', '酒后闹事'),
        ('fight', '打架斗殴'),
        ('other', '其他'),
    ]
    
    PROCESS_STATUS_CHOICES = [
        ('pending', '待处理'),
        ('processing', '处理中'),
        ('resolved', '已处理'),
    ]
    
    student = models.ForeignKey(Student, on_delete=models.CASCADE,
                              related_name='violations', verbose_name='学生')
    violation_type = models.CharField('违规类型', max_length=50, choices=VIOLATION_TYPE_CHOICES)
    description = models.TextField('违规描述')
    violation_date = models.DateTimeField('违规时间')
    photo = models.ImageField('证据照片', upload_to='violations/', blank=True, null=True)
    punishment = models.TextField('处罚措施', blank=True, null=True)
    process_status = models.CharField('处理状态', max_length=50, choices=PROCESS_STATUS_CHOICES, default='pending')
    process_opinion = models.TextField('处理意见', blank=True, null=True)
    points_deducted = models.IntegerField('扣除分数', default=0)
    recorded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,
                                   related_name='recorded_violations', verbose_name='记录人')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'violation_records'
        verbose_name = '违规记录'
        verbose_name_plural = '违规记录'
        ordering = ['-violation_date']
    
    def __str__(self) -> str:
        return f"{self.student} - {self.get_violation_type_display()} - {self.violation_date}"


class Item(models.Model):
    """宿舍物品模型"""
    ITEM_TYPE_CHOICES = [
        ('furniture', '家具'),
        ('appliance', '电器'),
        ('facility', '设施'),
        ('other', '其他'),
    ]
    
    name = models.CharField('物品名称', max_length=100)
    item_type = models.CharField('物品类型', max_length=50, choices=ITEM_TYPE_CHOICES)
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='items', verbose_name='房间')
    quantity = models.IntegerField('数量', default=1)
    purchase_date = models.DateField('购置日期', blank=True, null=True)
    status = models.CharField('状态', max_length=50, default='正常')
    note = models.TextField('备注', blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'items'
        verbose_name = '宿舍物品'
        verbose_name_plural = '宿舍物品'
        ordering = ['room', 'item_type']
    
    def __str__(self) -> str:
        return f"{self.room} - {self.name}"


class RepairRequest(models.Model):
    """报修申请模型"""
    REPAIR_TYPE_CHOICES = [
        ('bed', '床铺'),
        ('desk', '书桌'),
        ('light', '电灯'),
        ('tap', '水龙头'),
        ('ac', '空调'),
        ('door', '门窗'),
        ('other', '其他'),
    ]
    
    STATUS_CHOICES = [
        ('pending', '待处理'),
        ('processing', '处理中'),
        ('completed', '已完成'),
        ('rejected', '已拒绝'),
    ]
    
    request_number = models.CharField('报修单号', max_length=50, unique=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE,
                              related_name='repair_requests', verbose_name='申请学生')
    room = models.ForeignKey(Room, on_delete=models.CASCADE,
                           related_name='repair_requests', verbose_name='房间')
    repair_type = models.CharField('报修类型', max_length=50, choices=REPAIR_TYPE_CHOICES)
    description = models.TextField('问题描述')
    photo = models.ImageField('现场照片', upload_to='repairs/', blank=True, null=True)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='pending')
    process_note = models.TextField('处理说明', blank=True, null=True)
    process_photo = models.ImageField('维修照片', upload_to='repairs/process/', blank=True, null=True)
    processed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='processed_repairs', verbose_name='处理人')
    rating = models.IntegerField('满意度评分', blank=True, null=True, 
                                help_text='1-不满意, 2-一般, 3-满意')
    rating_comment = models.TextField('评价建议', blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    completed_at = models.DateTimeField('完成时间', blank=True, null=True)
    
    class Meta:
        db_table = 'repair_requests'
        verbose_name = '报修申请'
        verbose_name_plural = '报修申请'
        ordering = ['-created_at']
    
    def __str__(self) -> str:
        return f"{self.request_number} - {self.student} - {self.get_repair_type_display()}"


class Application(models.Model):
    """住宿申请模型（换宿、退宿、请假）"""
    APPLICATION_TYPE_CHOICES = [
        ('room_change', '换宿申请'),
        ('withdrawal', '退宿申请'),
        ('night_out', '夜间外出请假'),
    ]
    
    STATUS_CHOICES = [
        ('pending', '待审核'),
        ('approved', '已通过'),
        ('rejected', '已驳回'),
    ]
    
    application_number = models.CharField('申请单号', max_length=50, unique=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE,
                              related_name='applications', verbose_name='申请学生')
    application_type = models.CharField('申请类型', max_length=50, choices=APPLICATION_TYPE_CHOICES)
    reason = models.TextField('申请原因')
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='pending')
    review_opinion = models.TextField('审核意见', blank=True, null=True)
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='reviewed_applications', verbose_name='审核人')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    reviewed_at = models.DateTimeField('审核时间', blank=True, null=True)
    
    class Meta:
        db_table = 'applications'
        verbose_name = '住宿申请'
        verbose_name_plural = '住宿申请'
        ordering = ['-created_at']
    
    def __str__(self) -> str:
        return f"{self.application_number} - {self.student} - {self.get_application_type_display()}"


class Notification(models.Model):
    """消息通知模型"""
    NOTIFICATION_TYPE_CHOICES = [
        ('attendance', '查寝缺勤'),
        ('application', '申请审核'),
        ('repair', '报修进度'),
        ('violation', '违规通知'),
        ('system', '系统通知'),
    ]
    
    recipient = models.ForeignKey(User, on_delete=models.CASCADE,
                                 related_name='notifications', verbose_name='接收人')
    notification_type = models.CharField('通知类型', max_length=50, choices=NOTIFICATION_TYPE_CHOICES)
    title = models.CharField('标题', max_length=200)
    content = models.TextField('内容')
    is_read = models.BooleanField('是否已读', default=False)
    related_object_type = models.CharField('关联对象类型', max_length=50, blank=True, null=True)
    related_object_id = models.IntegerField('关联对象ID', blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'notifications'
        verbose_name = '消息通知'
        verbose_name_plural = '消息通知'
        ordering = ['-created_at']
    
    def __str__(self) -> str:
        return f"{self.recipient} - {self.title}"


class OperationLog(models.Model):
    """操作日志模型"""
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,
                           related_name='operation_logs', verbose_name='操作用户')
    operation = models.CharField('操作类型', max_length=100)
    module = models.CharField('功能模块', max_length=100)
    description = models.TextField('操作描述')
    ip_address = models.GenericIPAddressField('IP地址', blank=True, null=True)
    user_agent = models.TextField('User Agent', blank=True, null=True)
    is_success = models.BooleanField('是否成功', default=True)
    error_message = models.TextField('错误信息', blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'operation_logs'
        verbose_name = '操作日志'
        verbose_name_plural = '操作日志'
        ordering = ['-created_at']
    
    def __str__(self) -> str:
        return f"{self.user} - {self.operation} - {self.created_at}"


class SystemConfig(models.Model):
    """系统配置模型"""
    config_key = models.CharField('配置键', max_length=100, unique=True)
    config_value = models.TextField('配置值')
    description = models.TextField('描述', blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'system_configs'
        verbose_name = '系统配置'
        verbose_name_plural = '系统配置'
        ordering = ['config_key']
    
    def __str__(self) -> str:
        return f"{self.config_key} = {self.config_value}"
