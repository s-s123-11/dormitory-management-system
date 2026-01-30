from rest_framework import viewsets, status, filters, serializers
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import get_user_model
from django.db.models import Q, Count, F, Avg
from django.db import models
from django.utils import timezone
from datetime import datetime, timedelta
from django.http import HttpResponse
import uuid
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter

from .models import (
    User, Grade, Class, Student, Building, Room, Bed, BedAssignment,
    AttendanceCheck, AttendanceRecord, HygieneScore, ViolationRecord,
    Item, RepairRequest, Application, Notification, OperationLog, SystemConfig
)
from .serializers import (
    UserSerializer, UserCreateSerializer, GradeSerializer, ClassSerializer,
    StudentSerializer, StudentCreateSerializer, BuildingSerializer, RoomSerializer,
    BedSerializer, BedAssignmentSerializer, AttendanceCheckSerializer,
    AttendanceRecordSerializer, HygieneScoreSerializer, ViolationRecordSerializer,
    ItemSerializer, RepairRequestSerializer, ApplicationSerializer,
    NotificationSerializer, OperationLogSerializer, SystemConfigSerializer
)

User = get_user_model()


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """自定义登录序列化器"""
    def validate(self, attrs):
        # 首先检查用户是否存在
        username = attrs.get('username')
        password = attrs.get('password')
        
        try:
            user = User.objects.get(username=username)
            # 检查账号是否被禁用
            if not user.is_active or not user.is_active_account:
                raise serializers.ValidationError('账号已禁用，无法登录')
        except User.DoesNotExist:
            pass  # 让默认验证器处理
        
        # 调用父类的验证方法
        return super().validate(attrs)


class CustomTokenObtainPairView(TokenObtainPairView):
    """自定义登录视图"""
    serializer_class = CustomTokenObtainPairSerializer


class UserViewSet(viewsets.ModelViewSet):
    """用户视图集"""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['username', 'email', 'phone']
    ordering_fields = ['created_at', 'username']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer
        return UserSerializer
    
    def get_queryset(self):
        """根据角色过滤用户"""
        queryset = super().get_queryset()
        role = self.request.query_params.get('role')
        if role:
            queryset = queryset.filter(role=role)
        return queryset
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        """获取当前用户信息"""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def reset_password(self, request, pk=None):
        """重置用户密码"""
        user = self.get_object()
        new_password = request.data.get('new_password', '123456')
        user.set_password(new_password)
        user.save()
        return Response({'message': '密码重置成功'})
    
    @action(detail=True, methods=['post'])
    def toggle_active(self, request, pk=None):
        """启用/禁用用户"""
        user = self.get_object()
        # 同时修改 is_active 和 is_active_account
        user.is_active = not user.is_active
        user.is_active_account = user.is_active
        user.save()
        return Response({'message': f'用户已{"启用" if user.is_active else "禁用"}'})
    
    @action(detail=False, methods=['post'])
    def change_password(self, request):
        """修改密码"""
        user = request.user
        old_password = request.data.get('old_password')
        new_password = request.data.get('new_password')
        
        if not user.check_password(old_password):
            return Response({'error': '原密码错误'}, status=status.HTTP_400_BAD_REQUEST)
        
        user.set_password(new_password)
        user.save()
        return Response({'message': '密码修改成功'})


class GradeViewSet(viewsets.ModelViewSet):
    """年级视图集"""
    queryset = Grade.objects.all()
    serializer_class = GradeSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'code']


class ClassViewSet(viewsets.ModelViewSet):
    """班级视图集"""
    queryset = Class.objects.all()
    serializer_class = ClassSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'code']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        grade_id = self.request.query_params.get('grade_id')
        if grade_id:
            queryset = queryset.filter(grade_id=grade_id)
        return queryset


class StudentViewSet(viewsets.ModelViewSet):
    """学生视图集"""
    queryset = Student.objects.all()
    serializer_class = StudentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['student_id', 'user__username']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return StudentCreateSerializer
        return StudentSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # 班主任只能查看自己班级的学生
        if user.role == 'teacher':
            queryset = queryset.filter(class_info__teacher=user)
        # 学生只能查看自己
        elif user.role == 'student':
            queryset = queryset.filter(user=user)
        
        # 按班级筛选 - 兼容普通Django请求和DRF请求
        class_id = self.request.query_params.get('class_id') if hasattr(self.request, 'query_params') else self.request.GET.get('class_id')
        if class_id:
            queryset = queryset.filter(class_info_id=class_id)
        
        return queryset
    
    @action(detail=False, methods=['get'])
    def my_info(self, request):
        """获取当前学生信息"""
        try:
            student = Student.objects.get(user=request.user)
            serializer = self.get_serializer(student)
            return Response(serializer.data)
        except Student.DoesNotExist:
            return Response({'error': '学生信息不存在'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=False, methods=['post'])
    def update_my_info(self, request):
        """更新当前学生信息"""
        try:
            student = Student.objects.get(user=request.user)
            
            # 更新 User 模型的字段
            user = request.user
            if 'phone' in request.data:
                user.phone = request.data['phone']
                user.save()
            
            # 更新 Student 模型的字段
            allowed_fields = ['emergency_contact', 'emergency_phone']
            for field in allowed_fields:
                if field in request.data:
                    setattr(student, field, request.data[field])
            student.save()
            
            serializer = self.get_serializer(student)
            return Response(serializer.data)
        except Student.DoesNotExist:
            return Response({'error': '学生信息不存在'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=False, methods=['get'])
    def export_template(self, request):
        """导出学生信息导入模板"""
        # 创建工作簿
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "学生信息模板"
        
        # 设置表头
        headers = [
            '学号', '用户名', '姓名', '密码', '邮箱', '联系电话',
            '性别', '班级ID', '紧急联系人', '紧急联系电话'
        ]
        
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num, value=header)
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.fill = PatternFill(start_color='CCCCCC', end_color='CCCCCC', fill_type='solid')
        
        # 调整列宽
        for col_num in range(1, len(headers) + 1):
            ws.column_dimensions[get_column_letter(col_num)].width = 15
        
        # 添加示例行
        example_data = [
            ['2023001', 'zhangsan', '张三', 'password123', 'zhangsan@example.com', '13800138001', 
             'M', '1', '张父', '13800138002'],
            ['2023002', 'lisi', '李四', 'password123', 'lisi@example.com', '13800138003', 
             'F', '1', '李母', '13800138004']
        ]
        
        for row_num, row_data in enumerate(example_data, 2):
            for col_num, cell_value in enumerate(row_data, 1):
                ws.cell(row=row_num, column=col_num, value=cell_value)
        
        # 生成响应
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename=学生信息导入模板.xlsx'
        
        wb.save(response)
        return response
    
    @action(detail=False, methods=['post'])
    def batch_import(self, request):
        """批量导入学生信息"""
        if 'file' not in request.FILES:
            return Response({'error': '请上传文件'}, status=status.HTTP_400_BAD_REQUEST)
        
        file = request.FILES['file']
        
        # 检查文件类型
        if not file.name.endswith(('.xlsx', '.xls')):
            return Response({'error': '只支持上传Excel文件'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # 读取Excel文件
            wb = openpyxl.load_workbook(file)
            ws = wb.active
            
            # 读取数据
            imported_count = 0
            errors = []
            
            # 从第二行开始读取（第一行是表头）
            for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
                # 跳过空行
                if not any(cell for cell in row):
                    continue
                
                try:
                    # 提取数据
                    student_id = str(row[0]).strip() if row[0] else ''
                    username = str(row[1]).strip() if row[1] else ''
                    first_name = str(row[2]).strip() if row[2] else ''
                    password = str(row[3]).strip() if row[3] else '123456'  # 默认密码
                    email = str(row[4]).strip() if row[4] else ''
                    phone = str(row[5]).strip() if row[5] else ''
                    gender = str(row[6]).strip() if row[6] else 'M'
                    class_id = int(row[7]) if row[7] else None
                    emergency_contact = str(row[8]).strip() if row[8] else ''
                    emergency_phone = str(row[9]).strip() if row[9] else ''
                    
                    # 验证必填字段
                    if not student_id or not username or not first_name or not class_id:
                        errors.append(f'第{row_num}行数据不完整')
                        continue
                    
                    # 检查学号和用户名是否已存在
                    if Student.objects.filter(student_id=student_id).exists():
                        errors.append(f'第{row_num}行学号 {student_id} 已存在')
                        continue
                    
                    if User.objects.filter(username=username).exists():
                        errors.append(f'第{row_num}行用户名 {username} 已存在')
                        continue
                    
                    # 获取班级
                    try:
                        class_obj = Class.objects.get(id=class_id)
                    except Class.DoesNotExist:
                        errors.append(f'第{row_num}行班级ID {class_id} 不存在')
                        continue
                    
                    # 创建用户
                    user = User.objects.create_user(
                        username=username,
                        password=password,
                        email=email,
                        first_name=first_name,
                        phone=phone,
                        role='student'
                    )
                    
                    # 创建学生信息
                    Student.objects.create(
                        user=user,
                        student_id=student_id,
                        gender=gender,
                        class_info=class_obj,
                        emergency_contact=emergency_contact,
                        emergency_phone=emergency_phone
                    )
                    
                    imported_count += 1
                    
                except Exception as e:
                    errors.append(f'第{row_num}行处理失败: {str(e)}')
                    continue
        
            result = {
                'message': f'导入完成，成功导入{imported_count}条记录',
                'imported_count': imported_count
            }
            
            if errors:
                result['errors'] = errors
                return Response(result, status=status.HTTP_206_PARTIAL_CONTENT)
            else:
                return Response(result, status=status.HTTP_200_OK)
                
        except Exception as e:
            return Response({'error': f'文件处理失败: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def batch_export(self, request):
        """批量导出学生信息"""
        # 获取筛选条件 - 兼容普通Django请求和DRF请求
        class_id = request.query_params.get('class_id') if hasattr(request, 'query_params') else request.GET.get('class_id')
        grade_id = request.query_params.get('grade_id') if hasattr(request, 'query_params') else request.GET.get('grade_id')
        student_ids_param = request.query_params.get('student_ids', '')  # 逗号分隔的学生ID列表
        
        # 获取要导出的字段列表
        fields_param = request.query_params.get('fields', '')  # 逗号分隔的字段列表
        if fields_param:
            fields = [f.strip() for f in fields_param.split(',')]
        else:
            fields = ['student_id', 'username', 'first_name', 'email', 'phone', 
                     'gender', 'class_name', 'grade_name', 'emergency_contact', 
                     'emergency_phone', 'created_at']
        
        # 构建查询集 - 使用基础查询集，不应用权限过滤
        queryset = Student.objects.select_related('user', 'class_info', 'class_info__grade')
        
        # 应用用户权限过滤（与get_queryset相同的逻辑）
        user = request.user
        # 班主任只能导出自己班级的学生
        if user.role == 'teacher':
            queryset = queryset.filter(class_info__teacher=user)
        # 学生只能导出自己的信息
        elif user.role == 'student':
            queryset = queryset.filter(user=user)
        # 管理员可以导出所有数据（无需额外过滤）
        
        # 如果提供了学生ID列表，则只查询这些学生
        if student_ids_param:
            # 处理学生ID列表，确保只包含有效的数字
            student_ids = []
            for id_str in student_ids_param.split(','):
                id_str = id_str.strip()
                if id_str.isdigit():
                    student_ids.append(int(id_str))
            if student_ids:  # 只有在有有效ID时才过滤
                queryset = queryset.filter(id__in=student_ids)
        else:
            # 否则应用其他筛选条件
            if class_id:
                queryset = queryset.filter(class_info_id=class_id)
            
            if grade_id:
                queryset = queryset.filter(class_info__grade_id=grade_id)
        
        # 调试：输出查询集数量和用户角色
        print(f"User role: {user.role}")
        print(f"Exporting {queryset.count()} students")
        print(f"Query params: class_id={class_id}, grade_id={grade_id}, student_ids={student_ids_param}")
        
        # 创建工作簿
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "学生信息"
        
        # 定义所有可能的字段及其显示名称
        field_display_names = {
            'student_id': '学号',
            'username': '用户名',
            'first_name': '姓名',
            'email': '邮箱',
            'phone': '联系电话',
            'gender': '性别',
            'class_name': '班级名称',
            'grade_name': '年级名称',
            'emergency_contact': '紧急联系人',
            'emergency_phone': '紧急联系电话',
            'created_at': '创建时间',
            'id_card': '身份证号',  # 从User模型获取
            'is_active': '账号状态',
        }
        
        # 确保至少有一个字段
        if not fields:
            fields = ['student_id', 'username', 'first_name', 'email', 'phone', 
                     'gender', 'class_name', 'grade_name', 'emergency_contact', 
                     'emergency_phone', 'created_at']
        
        # 过滤出有效的字段
        valid_fields = [f for f in fields if f in field_display_names]
        if not valid_fields:
            valid_fields = ['student_id', 'username', 'first_name', 'email', 'phone', 
                           'gender', 'class_name', 'grade_name', 'emergency_contact', 
                           'emergency_phone', 'created_at']
        
        # 设置表头
        headers = [field_display_names[field] for field in valid_fields]
        
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num, value=header)
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.fill = PatternFill(start_color='CCCCCC', end_color='CCCCCC', fill_type='solid')
        
        # 调整列宽
        for col_num in range(1, len(headers) + 1):
            ws.column_dimensions[get_column_letter(col_num)].width = 15
        
        # 填充数据
        for row_num, student in enumerate(queryset, 2):
            print(f"Processing student: {student.student_id}, {student.user.first_name}")  # 调试信息
            for col_num, field in enumerate(valid_fields, 1):
                try:
                    if field == 'username':
                        value = getattr(student, 'user', None) and getattr(student.user, 'username', '') or ''
                    elif field == 'first_name':
                        value = getattr(student, 'user', None) and getattr(student.user, 'first_name', '') or ''
                    elif field == 'email':
                        value = getattr(student, 'user', None) and getattr(student.user, 'email', '') or ''
                    elif field == 'phone':
                        value = getattr(student, 'user', None) and getattr(student.user, 'phone', '') or ''
                    elif field == 'gender':
                        value = student.get_gender_display() if hasattr(student, 'get_gender_display') else ''
                    elif field == 'class_name':
                        value = getattr(student, 'class_info', None) and getattr(student.class_info, 'name', '') or ''
                    elif field == 'grade_name':
                        value = getattr(student, 'class_info', None) and getattr(student.class_info, 'grade', None) and getattr(student.class_info.grade, 'name', '') or ''
                    elif field == 'created_at':
                        value = student.created_at.strftime('%Y-%m-%d %H:%M:%S') if getattr(student, 'created_at', None) else ''
                    elif field == 'id_card':
                        value = getattr(student, 'user', None) and getattr(student.user, 'id_card', '') or ''
                    elif field == 'is_active':
                        user_obj = getattr(student, 'user', None)
                        value = '启用' if user_obj and user_obj.is_active else '禁用'
                    else:  # 默认字段
                        value = getattr(student, field, '') or ''
                    
                    print(f"Setting value: {value} for field: {field}")  # 调试信息
                    ws.cell(row=row_num, column=col_num, value=value)
                except Exception as e:
                    print(f"Error processing field {field} for student {student.id}: {e}")  # 调试信息
                    ws.cell(row=row_num, column=col_num, value='')
        
        # 生成响应
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename=学生信息.xlsx'
        
        wb.save(response)
        return response
    
    @action(detail=True, methods=['get'])
    def export_student_info(self, request, pk=None):
        """导出单个学生信息"""
        # 获取学生对象，应用权限控制
        user = request.user
        if user.role == 'student':
            # 学生只能导出自己的信息
            try:
                current_student = Student.objects.get(user=user)
                if int(pk) != current_student.id:
                    from rest_framework.exceptions import PermissionDenied
                    raise PermissionDenied("您没有权限导出其他学生的信息")
                student = current_student
            except Student.DoesNotExist:
                from rest_framework.exceptions import PermissionDenied
                raise PermissionDenied("您没有学生信息，无法导出")
        elif user.role == 'teacher':
            # 班主任只能导出自己班级的学生
            try:
                student = Student.objects.select_related('user', 'class_info', 'class_info__grade').get(id=pk, class_info__teacher=user)
            except Student.DoesNotExist:
                from rest_framework.exceptions import PermissionDenied
                raise PermissionDenied("您没有权限导出该学生的信息")
        else:
            # 管理员可以导出任意学生信息
            try:
                student = Student.objects.select_related('user', 'class_info', 'class_info__grade').get(id=pk)
            except Student.DoesNotExist:
                from rest_framework.exceptions import NotFound
                raise NotFound("学生信息不存在")
        
        # 获取要导出的字段列表
        fields_param = request.query_params.get('fields', '')  # 逗号分隔的字段列表
        if fields_param:
            fields = [f.strip() for f in fields_param.split(',')]
        else:
            fields = ['student_id', 'username', 'first_name', 'email', 'phone', 
                     'gender', 'class_name', 'grade_name', 'emergency_contact', 
                     'emergency_phone', 'created_at']
        
        # 定义所有可能的字段及其显示名称
        field_display_names = {
            'student_id': '学号',
            'username': '用户名',
            'first_name': '姓名',
            'email': '邮箱',
            'phone': '联系电话',
            'gender': '性别',
            'class_name': '班级名称',
            'grade_name': '年级名称',
            'emergency_contact': '紧急联系人',
            'emergency_phone': '紧急联系电话',
            'created_at': '创建时间',
            'id_card': '身份证号',  # 从User模型获取
            'is_active': '账号状态',
        }
        
        # 确保至少有一个字段
        if not fields:
            fields = ['student_id', 'username', 'first_name', 'email', 'phone', 
                     'gender', 'class_name', 'grade_name', 'emergency_contact', 
                     'emergency_phone', 'created_at']
        
        # 过滤出有效的字段
        valid_fields = [f for f in fields if f in field_display_names]
        if not valid_fields:
            valid_fields = ['student_id', 'username', 'first_name', 'email', 'phone', 
                           'gender', 'class_name', 'grade_name', 'emergency_contact', 
                           'emergency_phone', 'created_at']
        
        # 创建工作簿
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = f"{student.user.first_name}信息"
        
        # 设置表头
        headers = [field_display_names[field] for field in valid_fields]
        
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num, value=header)
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.fill = PatternFill(start_color='CCCCCC', end_color='CCCCCC', fill_type='solid')
        
        # 调整列宽
        for col_num in range(1, len(headers) + 1):
            ws.column_dimensions[get_column_letter(col_num)].width = 15
        
        # 填充数据 - 只有一行数据
        for col_num, field in enumerate(valid_fields, 1):
            try:
                if field == 'username':
                    value = getattr(student, 'user', None) and getattr(student.user, 'username', '') or ''
                elif field == 'first_name':
                    value = getattr(student, 'user', None) and getattr(student.user, 'first_name', '') or ''
                elif field == 'email':
                    value = getattr(student, 'user', None) and getattr(student.user, 'email', '') or ''
                elif field == 'phone':
                    value = getattr(student, 'user', None) and getattr(student.user, 'phone', '') or ''
                elif field == 'gender':
                    value = student.get_gender_display() if hasattr(student, 'get_gender_display') else ''
                elif field == 'class_name':
                    value = getattr(student, 'class_info', None) and getattr(student.class_info, 'name', '') or ''
                elif field == 'grade_name':
                    value = getattr(student, 'class_info', None) and getattr(student.class_info, 'grade', None) and getattr(student.class_info.grade, 'name', '') or ''
                elif field == 'created_at':
                    value = student.created_at.strftime('%Y-%m-%d %H:%M:%S') if getattr(student, 'created_at', None) else ''
                elif field == 'id_card':
                    value = getattr(student, 'user', None) and getattr(student.user, 'id_card', '') or ''
                elif field == 'is_active':
                    user_obj = getattr(student, 'user', None)
                    value = '启用' if user_obj and user_obj.is_active else '禁用'
                else:  # 默认字段
                    value = getattr(student, field, '') or ''
                
                ws.cell(row=2, column=col_num, value=value)
            except Exception as e:
                print(f"Error processing field {field} for student {student.id}: {e}")  # 调试信息
                ws.cell(row=2, column=col_num, value='')
        
        # 生成响应
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = f'attachment; filename={student.user.first_name}信息.xlsx'
        
        wb.save(response)
        return response


class BuildingViewSet(viewsets.ModelViewSet):
    """宿舍楼视图集"""
    queryset = Building.objects.all()
    serializer_class = BuildingSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'code']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        gender = self.request.query_params.get('gender')
        if gender:
            queryset = queryset.filter(gender=gender)
        
        grade_id = self.request.query_params.get('grade_id')
        if grade_id:
            queryset = queryset.filter(grade_id=grade_id)
        
        return queryset


class RoomViewSet(viewsets.ModelViewSet):
    """宿舍房间视图集"""
    queryset = Room.objects.all()
    serializer_class = RoomSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # 计算可用床位数：总床位数 - 已占用床位数
        # 注意：使用 annotated_available_beds 以避免与模型的 @property 冲突
        queryset = queryset.annotate(
            occupied_count=Count(
                'beds__bed_assignments',
                filter=Q(beds__bed_assignments__status='occupied')
            )
        ).annotate(
            annotated_available_beds=models.F('bed_count') - models.F('occupied_count')
        )
        
        building_id = self.request.query_params.get('building_id')
        if building_id:
            queryset = queryset.filter(building_id=building_id)
        floor = self.request.query_params.get('floor')
        if floor:
            queryset = queryset.filter(floor=floor)
        return queryset
    
    def perform_create(self, serializer):
        """创建房间时自动创建床位"""
        room = serializer.save()
        # 根据 bed_count 创建对应数量的床位
        for i in range(1, room.bed_count + 1):
            Bed.objects.create(
                room=room,
                bed_number=str(i)
            )
    
    def perform_update(self, serializer):
        """更新房间时，如果 bed_count 变化，同步调整床位数量"""
        room = self.get_object()
        old_bed_count = room.bed_count
        new_room = serializer.save()
        new_bed_count = new_room.bed_count
        
        if old_bed_count != new_bed_count:
            current_beds = Bed.objects.filter(room=new_room).count()
            
            if new_bed_count > current_beds:
                # 增加床位
                for i in range(current_beds + 1, new_bed_count + 1):
                    Bed.objects.create(
                        room=new_room,
                        bed_number=str(i)
                    )
            elif new_bed_count < current_beds:
                # 减少床位（只删除未占用的）
                beds_to_remove = current_beds - new_bed_count
                # 获取未被占用的床位
                unoccupied_beds = Bed.objects.filter(
                    room=new_room
                ).exclude(
                    bed_assignments__status='occupied'
                ).order_by('-bed_number')[:beds_to_remove]
                
                for bed in unoccupied_beds:
                    bed.delete()
    
    @action(detail=False, methods=['get'])
    def available_rooms(self, request):
        """获取有空床位的房间"""
        rooms = Room.objects.annotate(
            occupied=Count('beds__bed_assignments', filter=Q(beds__bed_assignments__status='occupied'))
        ).filter(occupied__lt=models.F('bed_count'))
        serializer = self.get_serializer(rooms, many=True)
        return Response(serializer.data)


class BedViewSet(viewsets.ModelViewSet):
    """床位视图集"""
    queryset = Bed.objects.all()
    serializer_class = BedSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        room_id = self.request.query_params.get('room_id')
        if room_id:
            queryset = queryset.filter(room_id=room_id)
        
        # 按年级筛选
        grade_id = self.request.query_params.get('grade_id')
        if grade_id:
            queryset = queryset.filter(room__building__grade_id=grade_id)
        
        # 过滤可用床位（排除已被占用的床位）
        available_only = self.request.query_params.get('available_only')
        if available_only and available_only.lower() in ['true', '1', 'yes']:
            # 排除状态为'occupied'的床位分配
            from django.db.models import Q
            occupied_bed_ids = BedAssignment.objects.filter(
                status='occupied'
            ).values_list('bed_id', flat=True)
            queryset = queryset.exclude(id__in=occupied_bed_ids)
        
        return queryset


class BedAssignmentViewSet(viewsets.ModelViewSet):
    """床位分配视图集"""
    queryset = BedAssignment.objects.all()
    serializer_class = BedAssignmentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # 学生只能查看自己的床位分配
        if user.role == 'student':
            try:
                student = Student.objects.get(user=user)
                queryset = queryset.filter(student=student)
            except Student.DoesNotExist:
                queryset = queryset.none()
        
        # 班主任可以查看自己班级学生的床位分配
        elif user.role == 'teacher':
            queryset = queryset.filter(student__class_info__teacher=user)
        
        # 按状态筛选
        status_param = self.request.query_params.get('status')
        if status_param:
            queryset = queryset.filter(status=status_param)
        
        return queryset
    
    def perform_create(self, serializer):
        student = serializer.validated_data.get('student')
        bed = serializer.validated_data.get('bed')
        status = serializer.validated_data.get('status', 'occupied')
        
        # 检查学生是否已经有占用状态的床位
        if status == 'occupied':
            existing_assignment = BedAssignment.objects.filter(
                student=student,
                status='occupied'
            ).exists()
            
            if existing_assignment:
                from rest_framework import serializers
                raise serializers.ValidationError(
                    {'student': '该学生已经分配了一个床位，不能重复分配'})
        
        # 检查学生年级是否与宿舍楼匹配
        if status == 'occupied' and bed and bed.room.building.grade:
            student_grade = student.class_info.grade
            building_grade = bed.room.building.grade
            if student_grade != building_grade:
                from rest_framework import serializers
                raise serializers.ValidationError(
                    {'bed': f'该宿舍楼只允许{building_grade.name}学生入住，{student_grade.name}学生不能分配到此楼'})


class AttendanceCheckViewSet(viewsets.ModelViewSet):
    """查寝任务视图集"""
    queryset = AttendanceCheck.objects.all()
    serializer_class = AttendanceCheckSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # 学生只能查看自己的查寝记录
        if user.role == 'student':
            try:
                student = Student.objects.get(user=user)
                queryset = queryset.filter(students=student)
            except Student.DoesNotExist:
                queryset = queryset.none()
        
        # 班主任只能查看自己班级的查寝任务
        elif user.role == 'teacher':
            queryset = queryset.filter(class_info__teacher=user)
        
        # 按状态筛选
        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        # 按日期筛选
        date = self.request.query_params.get('date')
        if date:
            queryset = queryset.filter(check_date=date)
        
        return queryset
    
    @action(detail=True, methods=['post'])
    def complete_check(self, request, pk=None):
        """完成查寝任务"""
        attendance_check = self.get_object()
        attendance_check.status = 'completed'
        attendance_check.completed_at = timezone.now()
        attendance_check.completed_by = request.user
        attendance_check.save()
        
        # 为每个学生创建查寝记录
        for student in attendance_check.students.all():
            AttendanceRecord.objects.get_or_create(
                attendance_check=attendance_check,
                student=student,
                defaults={
                    'status': 'absent',  # 默认为缺勤，可后续修改
                    'created_by': request.user
                }
            )
        
        serializer = self.get_serializer(attendance_check)
        return Response(serializer.data)


class AttendanceRecordViewSet(viewsets.ModelViewSet):
    """查寝记录视图集"""
    queryset = AttendanceRecord.objects.all()
    serializer_class = AttendanceRecordSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # 学生只能查看自己的查寝记录
        if user.role == 'student':
            try:
                student = Student.objects.get(user=user)
                queryset = queryset.filter(student=student)
            except Student.DoesNotExist:
                queryset = queryset.none()
        
        # 班主任只能查看自己班级学生的查寝记录
        elif user.role == 'teacher':
            queryset = queryset.filter(student__class_info__teacher=user)
        
        # 按状态筛选
        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        # 按日期范围筛选
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        if start_date:
            queryset = queryset.filter(created_at__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(created_at__date__lte=end_date)
        
        return queryset


class HygieneScoreViewSet(viewsets.ModelViewSet):
    """卫生评分视图集"""
    queryset = HygieneScore.objects.all()
    serializer_class = HygieneScoreSerializer
    permission_classes = [IsAuthenticated]
    
    def create(self, request, *args, **kwargs):
        """创建卫生评分，支持图片上传"""
        # 如果是文件上传，需要正确处理request.data
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)
    
    def update(self, request, *args, **kwargs):
        """更新卫生评分，支持图片上传"""
        instance = self.get_object()
        # 如果是文件上传，需要正确处理request.data
        serializer = self.get_serializer(instance, data=request.data, partial=kwargs.get('partial', False))
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # 学生只能查看自己房间的卫生评分
        if user.role == 'student':
            try:
                student = Student.objects.get(user=user)
                # 获取学生所在房间
                assignments = BedAssignment.objects.filter(student=student, status='occupied')
                bed_ids = [assignment.bed.id for assignment in assignments]
                room_ids = Bed.objects.filter(id__in=bed_ids).values_list('room_id', flat=True)
                queryset = queryset.filter(room_id__in=room_ids)
            except Student.DoesNotExist:
                queryset = queryset.none()
        
        # 班主任可以查看自己班级学生所在房间的卫生评分
        elif user.role == 'teacher':
            # 获取该教师班级的学生
            student_ids = Student.objects.filter(class_info__teacher=user).values_list('id', flat=True)
            # 获取这些学生分配的床位
            bed_ids = BedAssignment.objects.filter(
                student_id__in=student_ids, 
                status='occupied'
            ).values_list('bed_id', flat=True)
            # 获取床位所在的房间
            room_ids = Bed.objects.filter(id__in=bed_ids).values_list('room_id', flat=True)
            queryset = queryset.filter(room_id__in=room_ids)
        
        # 按房间筛选
        room_id = self.request.query_params.get('room_id')
        if room_id:
            queryset = queryset.filter(room_id=room_id)
        
        # 按日期范围筛选
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        if start_date:
            queryset = queryset.filter(created_at__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(created_at__date__lte=end_date)
        
        return queryset
    
    @action(detail=False, methods=['get'])
    def rankings(self, request):
        """获取卫生评分排名"""
        # 按房间统计平均分
        rankings = self.get_queryset().values('room__room_number', 'room__building__name').annotate(
            avg_score=Avg('score'),
            count=Count('id')
        ).order_by('-avg_score')
        
        return Response(list(rankings))


class ViolationRecordViewSet(viewsets.ModelViewSet):
    """违规记录视图集"""
    queryset = ViolationRecord.objects.all()
    serializer_class = ViolationRecordSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # 学生只能查看自己的违规记录
        if user.role == 'student':
            try:
                student = Student.objects.get(user=user)
                queryset = queryset.filter(student=student)
            except Student.DoesNotExist:
                queryset = queryset.none()
        
        # 班主任只能查看自己班级学生的违规记录
        elif user.role == 'teacher':
            queryset = queryset.filter(student__class_info__teacher=user)
        
        # 按状态筛选
        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        # 按日期范围筛选
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        if start_date:
            queryset = queryset.filter(created_at__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(created_at__date__lte=end_date)
        
        return queryset
    
    @action(detail=True, methods=['post'])
    def process_violation(self, request, pk=None):
        """处理违规记录"""
        violation = self.get_object()
        process_status = request.data.get('process_status')  # 使用不同的变量名避免冲突
        process_notes = request.data.get('process_notes', '')
        
        if process_status in ['resolved', 'pending', 'processing']:
            violation.process_status = process_status  # 注意：使用模型的process_status字段
            violation.process_notes = process_notes
            violation.processed_by = request.user
            violation.processed_at = timezone.now()
            violation.save()
            
            serializer = self.get_serializer(violation)
            return Response(serializer.data)
        else:
            return Response(
                {'error': '无效的状态值'}, 
                status=status.HTTP_400_BAD_REQUEST
            )


class ItemViewSet(viewsets.ModelViewSet):
    """物品视图集"""
    queryset = Item.objects.all()
    serializer_class = ItemSerializer
    permission_classes = [IsAuthenticated]


class RepairRequestViewSet(viewsets.ModelViewSet):
    """报修请求视图集"""
    queryset = RepairRequest.objects.all()
    serializer_class = RepairRequestSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # 学生只能查看自己提交的报修请求
        if user.role == 'student':
            queryset = queryset.filter(created_by=user)
        
        # 宿管员只能查看负责楼栋的报修请求
        elif user.role == 'dorm_manager':
            building_ids = Building.objects.filter(manager=user).values_list('id', flat=True)
            room_ids = Room.objects.filter(building_id__in=building_ids).values_list('id', flat=True)
            queryset = queryset.filter(room_id__in=room_ids)
        
        # 按状态筛选
        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        return queryset
    
    @action(detail=True, methods=['post'])
    def process_request(self, request, pk=None):
        """处理报修请求"""
        repair_request = self.get_object()
        status = request.data.get('status')
        process_notes = request.data.get('process_notes', '')
        
        if status in ['in_progress', 'completed', 'cancelled']:
            repair_request.status = status
            repair_request.process_notes = process_notes
            repair_request.processed_by = request.user
            repair_request.processed_at = timezone.now()
            repair_request.save()
            
            serializer = self.get_serializer(repair_request)
            return Response(serializer.data)
        else:
            return Response(
                {'error': '无效的状态值'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=True, methods=['post'])
    def rate_service(self, request, pk=None):
        """评价服务质量"""
        repair_request = self.get_object()
        if repair_request.status != 'completed':
            return Response(
                {'error': '只有已完成的报修请求才能评价'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        rating = request.data.get('rating')
        if rating and 1 <= rating <= 5:
            repair_request.rating = rating
            repair_request.save()
            
            serializer = self.get_serializer(repair_request)
            return Response(serializer.data)
        else:
            return Response(
                {'error': '评价分数必须在1-5之间'}, 
                status=status.HTTP_400_BAD_REQUEST
            )


class ApplicationViewSet(viewsets.ModelViewSet):
    """申请视图集"""
    queryset = Application.objects.all()
    serializer_class = ApplicationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # 学生只能查看自己提交的申请
        if user.role == 'student':
            queryset = queryset.filter(student__user=user)
        
        # 班主任只能查看自己班级学生的申请
        elif user.role == 'teacher':
            queryset = queryset.filter(student__class_info__teacher=user)
        
        # 按状态筛选
        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        # 按申请类型筛选
        application_type = self.request.query_params.get('application_type')
        if application_type:
            queryset = queryset.filter(application_type=application_type)
        
        return queryset
    
    @action(detail=True, methods=['post'])
    def review_application(self, request, pk=None):
        """审核申请"""
        application = self.get_object()
        status = request.data.get('status')
        review_notes = request.data.get('review_notes', '')
        
        if status in ['approved', 'rejected']:
            application.status = status
            application.review_notes = review_notes
            application.reviewed_by = request.user
            application.reviewed_at = timezone.now()
            application.save()
            
            serializer = self.get_serializer(application)
            return Response(serializer.data)
        else:
            return Response(
                {'error': '无效的审核状态'}, 
                status=status.HTTP_400_BAD_REQUEST
            )


class NotificationViewSet(viewsets.ModelViewSet):
    """通知视图集"""
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # 普通用户只能查看自己的通知
        queryset = queryset.filter(recipient=user)
        
        # 按已读状态筛选
        unread_only = self.request.query_params.get('unread_only')
        if unread_only and unread_only.lower() in ['true', '1', 'yes']:
            queryset = queryset.filter(is_read=False)
        
        return queryset
    
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """标记通知为已读"""
        notification = self.get_object()
        # 确保通知是发给当前用户的
        if request.user == notification.recipient:
            notification.is_read = True
            notification.read_at = timezone.now()
            notification.save()
            
            return Response({'message': '通知已标记为已读'})
        else:
            return Response(
                {'error': '无权限操作此通知'}, 
                status=status.HTTP_403_FORBIDDEN
            )
    
    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        """标记所有通知为已读"""
        notifications = self.get_queryset().filter(is_read=False)
        notifications.update(is_read=True, read_at=timezone.now())
        
        return Response({'message': f'已标记{notifications.count()}条通知为已读'})
    
    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        """获取未读通知数量"""
        # 直接构建查询集，而不是使用self.get_queryset()
        queryset = Notification.objects.filter(recipient=request.user, is_read=False)
        count = queryset.count()
        return Response({'unread_count': count})


class OperationLogViewSet(viewsets.ReadOnlyModelViewSet):
    """操作日志视图集"""
    queryset = OperationLog.objects.all()
    serializer_class = OperationLogSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        # 只有管理员可以查看操作日志
        if self.request.user.role != 'admin':
            return OperationLog.objects.none()
        
        # 按用户筛选
        user_id = self.request.query_params.get('user_id')
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        
        # 按操作类型筛选
        operation_type = self.request.query_params.get('operation_type')
        if operation_type:
            queryset = queryset.filter(operation_type=operation_type)
        
        # 按日期范围筛选
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        if start_date:
            queryset = queryset.filter(timestamp__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(timestamp__date__lte=end_date)
        
        return queryset


class SystemConfigViewSet(viewsets.ModelViewSet):
    """系统配置视图集"""
    queryset = SystemConfig.objects.all()
    serializer_class = SystemConfigSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        # 只有管理员可以管理系统配置
        if self.request.user.role != 'admin':
            return SystemConfig.objects.none()
        return queryset


class StatisticsViewSet(viewsets.ViewSet):
    """统计视图集"""
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        # 只有管理员可以查看统计数据
        if self.request.user.role != 'admin':
            return None
        return None
    
    @action(detail=False, methods=['get'])
    def dashboard_stats(self, request):
        """获取仪表板统计信息"""
        if request.user.role != 'admin':
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("您没有权限查看统计数据")
        
        # 统计学生总数
        total_students = Student.objects.count()
        
        # 统计班级总数
        total_classes = Class.objects.count()
        
        # 统计宿舍楼总数
        total_buildings = Building.objects.count()
        
        # 统计房间总数
        total_rooms = Room.objects.count()
        
        # 统计床位总数和已占用床位数
        total_beds = Bed.objects.count()
        occupied_beds = BedAssignment.objects.filter(status='occupied').count()
        
        # 统计今日查寝记录
        today_attendance_count = AttendanceRecord.objects.filter(
            created_at__date=timezone.now().date()
        ).count()
        
        # 统计违规记录
        total_violations = ViolationRecord.objects.count()
        recent_violations = ViolationRecord.objects.filter(
            created_at__date=timezone.now().date()
        ).count()
        
        stats = {
            'total_students': total_students,
            'total_classes': total_classes,
            'total_buildings': total_buildings,
            'total_rooms': total_rooms,
            'total_beds': total_beds,
            'occupied_beds': occupied_beds,
            'available_beds': total_beds - occupied_beds,
            'today_attendance_count': today_attendance_count,
            'total_violations': total_violations,
            'recent_violations': recent_violations,
        }
        
        return Response(stats)
    
    @action(detail=False, methods=['get'])
    def student_distribution(self, request):
        """获取学生分布统计"""
        if request.user.role != 'admin':
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("您没有权限查看统计数据")
        
        # 按年级统计学生分布
        grade_stats = []
        for grade in Grade.objects.all():
            grade_student_count = Student.objects.filter(
                class_info__grade=grade
            ).count()
            grade_stats.append({
                'grade_name': grade.name,
                'student_count': grade_student_count
            })
        
        # 按性别统计学生分布
        gender_stats = []
        gender_choices = Student._meta.get_field('gender').choices
        for gender_value, gender_label in gender_choices:
            gender_count = Student.objects.filter(gender=gender_value).count()
            gender_stats.append({
                'gender': gender_label,
                'count': gender_count
            })
        
        return Response({
            'by_grade': grade_stats,
            'by_gender': gender_stats
        })


from rest_framework import viewsets, status, filters, serializers
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import get_user_model
from django.db.models import Q, Count, F, Avg
from django.db import models
from django.utils import timezone
from datetime import datetime, timedelta
from django.http import HttpResponse
import uuid
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
from django.core.files.storage import default_storage
from django.conf import settings
import os
import uuid
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def upload_file(request):
    """通用文件上传接口"""
    if 'file' not in request.FILES:
        return Response({'error': '没有上传文件'}, status=status.HTTP_400_BAD_REQUEST)
    
    uploaded_file = request.FILES['file']
    
    # 检查文件类型
    allowed_types = [
        'image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp',
        'application/pdf',
        'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        'application/vnd.ms-excel', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    ]
    
    if uploaded_file.content_type not in allowed_types:
        return Response({'error': '不支持的文件类型'}, status=status.HTTP_400_BAD_REQUEST)
    
    # 检查文件大小 (50MB限制)
    if uploaded_file.size > 50 * 1024 * 1024:  # 50MB
        return Response({'error': '文件大小超过限制(50MB)'}, status=status.HTTP_400_BAD_REQUEST)
    
    # 根据上传类型创建子目录
    upload_type = request.POST.get('upload_type', 'general')
    
    # 特殊处理某些上传类型，映射到正确的目录结构
    if upload_type == 'hygiene_deduction_evidence':
        upload_path = 'hygiene/'  # 使用与photo字段相同的路径
    elif upload_type == 'hygiene_photo':
        upload_path = 'hygiene/'
    elif upload_type == 'violation_photo':
        upload_path = 'violations/'
    elif upload_type == 'repair_photo':
        upload_path = 'repairs/'
    elif upload_type == 'repair_process_photo':
        upload_path = 'repairs/process/'
    else:
        upload_path = f'uploads/{upload_type}/'
    
    # 生成唯一文件名
    file_ext = os.path.splitext(uploaded_file.name)[1]
    unique_filename = f'{uuid.uuid4()}{file_ext}'
    file_path = os.path.join(upload_path, unique_filename)
    
    # 保存文件
    file_url = default_storage.save(file_path, uploaded_file)
    
    return Response({
        'url': f'{settings.MEDIA_URL}{file_url}',
        'filename': unique_filename,
        'original_name': uploaded_file.name,
        'size': uploaded_file.size,
        'type': uploaded_file.content_type
    })


from .models import (
    User, Grade, Class, Student, Building, Room, Bed, BedAssignment,
    AttendanceCheck, AttendanceRecord, HygieneScore, ViolationRecord,
    Item, RepairRequest, Application, Notification, OperationLog, SystemConfig
)
from .serializers import (
    UserSerializer, UserCreateSerializer, GradeSerializer, ClassSerializer,
    StudentSerializer, StudentCreateSerializer, BuildingSerializer, RoomSerializer,
    BedSerializer, BedAssignmentSerializer, AttendanceCheckSerializer,
    AttendanceRecordSerializer, HygieneScoreSerializer, ViolationRecordSerializer,
    ItemSerializer, RepairRequestSerializer, ApplicationSerializer,
    NotificationSerializer, OperationLogSerializer, SystemConfigSerializer
)

User = get_user_model()


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """自定义登录序列化器"""
    def validate(self, attrs):
        # 首先检查用户是否存在
        username = attrs.get('username')
        password = attrs.get('password')
        
        try:
            user = User.objects.get(username=username)
            # 检查账号是否被禁用
            if not user.is_active or not user.is_active_account:
                raise serializers.ValidationError('账号已禁用，无法登录')
        except User.DoesNotExist:
            pass  # 让默认验证器处理
        
        # 调用父类的验证方法
        return super().validate(attrs)


class CustomTokenObtainPairView(TokenObtainPairView):
    """自定义登录视图"""
    serializer_class = CustomTokenObtainPairSerializer


class UserViewSet(viewsets.ModelViewSet):
    """用户视图集"""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['username', 'email', 'phone']
    ordering_fields = ['created_at', 'username']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer
        return UserSerializer
    
    def get_queryset(self):
        """根据角色过滤用户"""
        queryset = super().get_queryset()
        role = self.request.query_params.get('role')
        if role:
            queryset = queryset.filter(role=role)
        return queryset
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        """获取当前用户信息"""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def reset_password(self, request, pk=None):
        """重置用户密码"""
        user = self.get_object()
        new_password = request.data.get('new_password', '123456')
        user.set_password(new_password)
        user.save()
        return Response({'message': '密码重置成功'})
    
    @action(detail=True, methods=['post'])
    def toggle_active(self, request, pk=None):
        """启用/禁用用户"""
        user = self.get_object()
        # 同时修改 is_active 和 is_active_account
        user.is_active = not user.is_active
        user.is_active_account = user.is_active
        user.save()
        return Response({'message': f'用户已{"启用" if user.is_active else "禁用"}'})
    
    @action(detail=False, methods=['post'])
    def change_password(self, request):
        """修改密码"""
        user = request.user
        old_password = request.data.get('old_password')
        new_password = request.data.get('new_password')
        
        if not user.check_password(old_password):
            return Response({'error': '原密码错误'}, status=status.HTTP_400_BAD_REQUEST)
        
        user.set_password(new_password)
        user.save()
        return Response({'message': '密码修改成功'})


class GradeViewSet(viewsets.ModelViewSet):
    """年级视图集"""
    queryset = Grade.objects.all()
    serializer_class = GradeSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'code']


class ClassViewSet(viewsets.ModelViewSet):
    """班级视图集"""
    queryset = Class.objects.all()
    serializer_class = ClassSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'code']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        grade_id = self.request.query_params.get('grade_id')
        if grade_id:
            queryset = queryset.filter(grade_id=grade_id)
        return queryset


class StudentViewSet(viewsets.ModelViewSet):
    """学生视图集"""
    queryset = Student.objects.all()
    serializer_class = StudentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['student_id', 'user__username']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return StudentCreateSerializer
        return StudentSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # 班主任只能查看自己班级的学生
        if user.role == 'teacher':
            queryset = queryset.filter(class_info__teacher=user)
        # 学生只能查看自己
        elif user.role == 'student':
            queryset = queryset.filter(user=user)
        
        # 按班级筛选 - 兼容普通Django请求和DRF请求
        class_id = self.request.query_params.get('class_id') if hasattr(self.request, 'query_params') else self.request.GET.get('class_id')
        if class_id:
            queryset = queryset.filter(class_info_id=class_id)
        
        return queryset
    
    @action(detail=False, methods=['get'])
    def my_info(self, request):
        """获取当前学生信息"""
        try:
            student = Student.objects.get(user=request.user)
            serializer = self.get_serializer(student)
            return Response(serializer.data)
        except Student.DoesNotExist:
            return Response({'error': '学生信息不存在'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=False, methods=['post'])
    def update_my_info(self, request):
        """更新当前学生信息"""
        try:
            student = Student.objects.get(user=request.user)
            
            # 更新 User 模型的字段
            user = request.user
            if 'phone' in request.data:
                user.phone = request.data['phone']
                user.save()
            
            # 更新 Student 模型的字段
            allowed_fields = ['emergency_contact', 'emergency_phone']
            for field in allowed_fields:
                if field in request.data:
                    setattr(student, field, request.data[field])
            student.save()
            
            serializer = self.get_serializer(student)
            return Response(serializer.data)
        except Student.DoesNotExist:
            return Response({'error': '学生信息不存在'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=False, methods=['get'])
    def export_template(self, request):
        """导出学生信息导入模板"""
        # 创建工作簿
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "学生信息模板"
        
        # 设置表头
        headers = [
            '学号', '用户名', '姓名', '密码', '邮箱', '联系电话',
            '性别', '班级ID', '紧急联系人', '紧急联系电话'
        ]
        
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num, value=header)
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.fill = PatternFill(start_color='CCCCCC', end_color='CCCCCC', fill_type='solid')
        
        # 调整列宽
        for col_num in range(1, len(headers) + 1):
            ws.column_dimensions[get_column_letter(col_num)].width = 15
        
        # 添加示例行
        example_data = [
            ['2023001', 'zhangsan', '张三', 'password123', 'zhangsan@example.com', '13800138001', 
             'M', '1', '张父', '13800138002'],
            ['2023002', 'lisi', '李四', 'password123', 'lisi@example.com', '13800138003', 
             'F', '1', '李母', '13800138004']
        ]
        
        for row_num, row_data in enumerate(example_data, 2):
            for col_num, cell_value in enumerate(row_data, 1):
                ws.cell(row=row_num, column=col_num, value=cell_value)
        
        # 生成响应
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename=学生信息导入模板.xlsx'
        
        wb.save(response)
        return response
    
    @action(detail=False, methods=['post'])
    def batch_import(self, request):
        """批量导入学生信息"""
        if 'file' not in request.FILES:
            return Response({'error': '请上传文件'}, status=status.HTTP_400_BAD_REQUEST)
        
        file = request.FILES