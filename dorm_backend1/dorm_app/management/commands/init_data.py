from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from dorm_app.models import *
from datetime import date

User = get_user_model()


class Command(BaseCommand):
    help = '初始化宿舍管理系统数据'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('开始初始化数据...'))

        # 创建超级管理员
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser(
                username='admin',
                email='admin@dorm.com',
                password='admin123456',
                role='admin',
                phone='13800000000'
            )
            self.stdout.write(self.style.SUCCESS('✓ 创建管理员账号: admin/admin123456'))
        else:
            admin = User.objects.get(username='admin')
            admin.set_password('admin123456')
            admin.role = 'admin'
            admin.save()
            self.stdout.write(self.style.SUCCESS('✓ 更新管理员密码: admin/admin123456'))

        # 创建年级
        grades = [
            {'name': '高一年级', 'code': 'G1'},
            {'name': '高二年级', 'code': 'G2'},
            {'name': '高三年级', 'code': 'G3'},
        ]
        for grade_data in grades:
            grade, created = Grade.objects.get_or_create(**grade_data)
            if created:
                self.stdout.write(self.style.SUCCESS(f'✓ 创建年级: {grade.name}'))

        # 创建宿管老师
        dorm_manager_user, created = User.objects.get_or_create(
            username='dorm_manager',
            defaults={
                'email': 'dormmanager@dorm.com',
                'role': 'dorm_manager',
                'phone': '13800000001'
            }
        )
        if created:
            dorm_manager_user.set_password('123456')
            dorm_manager_user.save()
            self.stdout.write(self.style.SUCCESS('✓ 创建宿管员账号: dorm_manager/123456'))

        # 创建班主任
        teacher_user, created = User.objects.get_or_create(
            username='teacher_wang',
            defaults={
                'first_name': '王老师',
                'email': 'teacher@dorm.com',
                'role': 'teacher',
                'phone': '13800000002'
            }
        )
        if created:
            teacher_user.set_password('123456')
            teacher_user.save()
            self.stdout.write(self.style.SUCCESS('✓ 创建班主任账号: teacher_wang/123456'))

        # 创建班级
        grade1 = Grade.objects.get(code='G1')
        class1, created = Class.objects.get_or_create(
            code='G1C1',
            defaults={
                'name': '高一1班',
                'grade': grade1,
                'teacher': teacher_user
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'✓ 创建班级: {class1.name}'))

        # 创建宿舍楼
        boy_building, created = Building.objects.get_or_create(
            code='B1',
            defaults={
                'name': '1号男生宿舍楼',
                'gender': 'M',
                'floor_count': 6,
                'manager': dorm_manager_user,
                'description': '男生宿舍楼，共6层'
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'✓ 创建宿舍楼: {boy_building.name}'))

        girl_building, created = Building.objects.get_or_create(
            code='B2',
            defaults={
                'name': '2号女生宿舍楼',
                'gender': 'F',
                'floor_count': 6,
                'manager': dorm_manager_user,
                'description': '女生宿舍楼，共6层'
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'✓ 创建宿舍楼: {girl_building.name}'))

        # 创建房间和床位
        # 男生宿舍楼
        for floor in range(1, 4):  # 创建3层
            for room_num in range(1, 4):  # 每层3个房间
                room_number = f"{floor}0{room_num}"
                room, created = Room.objects.get_or_create(
                    building=boy_building,
                    room_number=room_number,
                    defaults={
                        'floor': floor,
                        'bed_count': 6,
                        'description': f'{floor}楼{room_num}号房间'
                    }
                )
                if created:
                    self.stdout.write(self.style.SUCCESS(f'✓ 创建房间: {room}'))
                    # 为每个房间创建床位
                    for bed_num in range(1, 7):
                        Bed.objects.create(
                            room=room,
                            bed_number=str(bed_num)
                        )
        
        # 女生宿舍楼
        for floor in range(1, 4):  # 创建3层
            for room_num in range(1, 4):  # 每层3个房间
                room_number = f"{floor}0{room_num}"
                room, created = Room.objects.get_or_create(
                    building=girl_building,
                    room_number=room_number,
                    defaults={
                        'floor': floor,
                        'bed_count': 6,
                        'description': f'{floor}楼{room_num}号房间'
                    }
                )
                if created:
                    self.stdout.write(self.style.SUCCESS(f'✓ 创建房间: {room}'))
                    # 为每个房间创建床位
                    for bed_num in range(1, 7):
                        Bed.objects.create(
                            room=room,
                            bed_number=str(bed_num)
                        )

        # 创建学生
        students_data = [
            {'student_id': '2024001', 'username': 'zhang_san', 'name': '张三', 'gender': 'M'},
            {'student_id': '2024002', 'username': 'li_si', 'name': '李四', 'gender': 'M'},
            {'student_id': '2024003', 'username': 'wang_wu', 'name': '王五', 'gender': 'M'},
        ]

        for student_data in students_data:
            user, created = User.objects.get_or_create(
                username=student_data['username'],
                defaults={
                    'first_name': student_data['name'],
                    'email': f"{student_data['username']}@student.com",
                    'role': 'student',
                    'phone': f"138000000{student_data['student_id'][-2:]}"
                }
            )
            if created:
                user.set_password('123456')
                user.save()
                
                student, s_created = Student.objects.get_or_create(
                    student_id=student_data['student_id'],
                    defaults={
                        'user': user,
                        'gender': student_data['gender'],
                        'class_info': class1,
                        'emergency_contact': '家长',
                        'emergency_phone': '13900000000'
                    }
                )
                if s_created:
                    self.stdout.write(self.style.SUCCESS(
                        f'✓ 创建学生: {student_data["username"]}/123456 - {student_data["name"]}'
                    ))

        # 分配床位
        students = Student.objects.all()[:3]
        beds = Bed.objects.filter(room__building=boy_building)[:3]

        for idx, student in enumerate(students):
            if not BedAssignment.objects.filter(student=student, status='occupied').exists():
                BedAssignment.objects.create(
                    student=student,
                    bed=beds[idx],
                    status='occupied',
                    start_date=date(2024, 9, 1),
                    reason='新学期入住',
                    created_by=admin
                )
                self.stdout.write(self.style.SUCCESS(
                    f'✓ 分配床位: {student.user.username} -> {beds[idx]}'
                ))

        # 创建系统配置
        configs = [
            {'config_key': 'check_time_evening', 'config_value': '22:00', 'description': '晚间查寝时间'},
            {'config_key': 'hygiene_check_day', 'config_value': '周五', 'description': '卫生检查日'},
            {'config_key': 'violation_warning_count', 'config_value': '3', 'description': '违规警告次数阈值'},
        ]

        for config_data in configs:
            config, created = SystemConfig.objects.get_or_create(
                config_key=config_data['config_key'],
                defaults={
                    'config_value': config_data['config_value'],
                    'description': config_data['description']
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'✓ 创建系统配置: {config.config_key}'))

        self.stdout.write(self.style.SUCCESS('\n数据初始化完成!'))
        self.stdout.write(self.style.SUCCESS('\n可用账号:'))
        self.stdout.write(self.style.SUCCESS('管理员: admin/admin123456'))
        self.stdout.write(self.style.SUCCESS('宿管员: dorm_manager/123456'))
        self.stdout.write(self.style.SUCCESS('班主任: teacher_wang/123456'))
        self.stdout.write(self.style.SUCCESS('学生: zhang_san/123456, li_si/123456, wang_wu/123456'))
