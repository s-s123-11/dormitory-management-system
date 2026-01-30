import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'Login',
      component: () => import('@/views/Login.vue'),
      meta: { requiresAuth: false }
    },
    {
      path: '/',
      name: 'Layout',
      component: () => import('@/views/Layout.vue'),
      redirect: '/dashboard',
      meta: { requiresAuth: true },
      children: [
        {
          path: '/dashboard',
          name: 'Dashboard',
          component: () => import('@/views/Dashboard.vue'),
          meta: { title: '首页', icon: 'HomeFilled' }
        },
        // 系统管理员路由
        {
          path: '/users',
          name: 'Users',
          component: () => import('@/views/admin/Users.vue'),
          meta: { title: '用户管理', icon: 'User', roles: ['admin'] }
        },
        {
          path: '/grades',
          name: 'Grades',
          component: () => import('@/views/admin/Grades.vue'),
          meta: { title: '年级管理', icon: 'Reading', roles: ['admin'] }
        },
        {
          path: '/classes',
          name: 'Classes',
          component: () => import('@/views/admin/Classes.vue'),
          meta: { title: '班级管理', icon: 'School', roles: ['admin'] }
        },
        // 宿舍管理
        {
          path: '/buildings',
          name: 'Buildings',
          component: () => import('@/views/dorm/Buildings.vue'),
          meta: { title: '宿舍楼管理', icon: 'OfficeBuilding', roles: ['admin', 'dorm_manager'] }
        },
        {
          path: '/rooms',
          name: 'Rooms',
          component: () => import('@/views/dorm/Rooms.vue'),
          meta: { title: '房间管理', icon: 'House', roles: ['admin', 'dorm_manager'] }
        },
        {
          path: '/bed-assignments',
          name: 'BedAssignments',
          component: () => import('@/views/dorm/BedAssignments.vue'),
          meta: { title: '床位分配', icon: 'List', roles: ['admin', 'dorm_manager'] }
        },
        // 查寝管理
        {
          path: '/attendance-checks',
          name: 'AttendanceChecks',
          component: () => import('@/views/attendance/AttendanceChecks.vue'),
          meta: { title: '查寝任务', icon: 'Calendar', roles: ['admin', 'dorm_manager'] }
        },
        {
          path: '/attendance-records',
          name: 'AttendanceRecords',
          component: () => import('@/views/attendance/AttendanceRecords.vue'),
          meta: { title: '查寝记录', icon: 'Tickets', roles: ['admin', 'dorm_manager', 'teacher'] }
        },
        // 卫生与违规
        {
          path: '/hygiene-scores',
          name: 'HygieneScores',
          component: () => import('@/views/hygiene/HygieneScores.vue'),
          meta: { title: '卫生评分', icon: 'Medal', roles: ['admin', 'dorm_manager'] }
        },
        {
          path: '/violations',
          name: 'Violations',
          component: () => import('@/views/violation/Violations.vue'),
          meta: { title: '违规记录', icon: 'Warning', roles: ['admin', 'dorm_manager', 'teacher'] }
        },
        // 报修管理
        {
          path: '/repairs',
          name: 'Repairs',
          component: () => import('@/views/repair/Repairs.vue'),
          meta: { title: '报修管理', icon: 'Tools' }
        },
        // 申请管理
        {
          path: '/applications',
          name: 'Applications',
          component: () => import('@/views/application/Applications.vue'),
          meta: { title: '住宿申请', icon: 'DocumentCopy' }
        },
        // 学生相关
        {
          path: '/students',
          name: 'Students',
          component: () => import('@/views/student/Students.vue'),
          meta: { title: '学生管理', icon: 'UserFilled', roles: ['admin', 'dorm_manager', 'teacher'] }
        },
        {
          path: '/my-info',
          name: 'MyInfo',
          component: () => import('@/views/student/MyInfo.vue'),
          meta: { title: '我的信息', icon: 'User', roles: ['student'] }
        },
        // 通知
        {
          path: '/notifications',
          name: 'Notifications',
          component: () => import('@/views/Notifications.vue'),
          meta: { title: '消息通知', icon: 'Bell' }
        }
      ]
    }
  ]
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  
  // 如果是去登录页
  if (to.path === '/login') {
    if (userStore.isLoggedIn) {
      // 已登录，跳转到首页
      next('/dashboard')
    } else {
      // 未登录，正常访问登录页
      next()
    }
    return
  }
  
  // 如果需要登录才能访问
  if (to.meta.requiresAuth !== false) {
    if (!userStore.isLoggedIn) {
      // 未登录，跳转到登录页
      next('/login')
      return
    }
    
    // 检查角色权限
    if (to.meta.roles && to.meta.roles.length > 0 && !to.meta.roles.includes(userStore.userRole)) {
      // 没有权限访问该路由，跳转到首页
      next('/dashboard')
      return
    }
  }
  
  // 正常访问
  next()
})

export default router
