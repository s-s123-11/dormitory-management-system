import request from '@/utils/request'

// 认证相关
export const authAPI = {
  // 登录
  login(data) {
    return request({
      url: '/auth/login/',
      method: 'post',
      data
    })
  },
  
  // 刷新token
  refreshToken(data) {
    return request({
      url: '/auth/refresh/',
      method: 'post',
      data
    })
  },
  
  // 修改密码
  changePassword(data) {
    return request({
      url: '/users/change_password/',
      method: 'post',
      data
    })
  }
}

// 用户相关
export const userAPI = {
  // 获取当前用户信息
  getMe() {
    return request({
      url: '/users/me/',
      method: 'get'
    })
  },
  
  // 获取用户列表
  getList(params) {
    return request({
      url: '/users/',
      method: 'get',
      params
    })
  },
  
  // 创建用户
  create(data) {
    return request({
      url: '/users/',
      method: 'post',
      data
    })
  },
  
  // 更新用户
  update(id, data) {
    return request({
      url: `/users/${id}/`,
      method: 'put',
      data
    })
  },
  
  // 删除用户
  delete(id) {
    return request({
      url: `/users/${id}/`,
      method: 'delete'
    })
  },
  
  // 重置密码
  resetPassword(id, data) {
    return request({
      url: `/users/${id}/reset_password/`,
      method: 'post',
      data
    })
  },
  
  // 启用/禁用用户
  toggleActive(id) {
    return request({
      url: `/users/${id}/toggle_active/`,
      method: 'post'
    })
  }
}

// 年级相关
export const gradeAPI = {
  getList(params) {
    return request({
      url: '/grades/',
      method: 'get',
      params
    })
  },
  
  create(data) {
    return request({
      url: '/grades/',
      method: 'post',
      data
    })
  },
  
  update(id, data) {
    return request({
      url: `/grades/${id}/`,
      method: 'put',
      data
    })
  },
  
  delete(id) {
    return request({
      url: `/grades/${id}/`,
      method: 'delete'
    })
  }
}

// 班级相关
export const classAPI = {
  getList(params) {
    return request({
      url: '/classes/',
      method: 'get',
      params
    })
  },
  
  create(data) {
    return request({
      url: '/classes/',
      method: 'post',
      data
    })
  },
  
  update(id, data) {
    return request({
      url: `/classes/${id}/`,
      method: 'put',
      data
    })
  },
  
  delete(id) {
    return request({
      url: `/classes/${id}/`,
      method: 'delete'
    })
  }
}

// 学生相关
export const studentAPI = {
  getList(params) {
    return request({
      url: '/students/',
      method: 'get',
      params
    })
  },
  
  getMyInfo() {
    return request({
      url: '/students/my_info/',
      method: 'get'
    })
  },
  
  updateMyInfo(data) {
    return request({
      url: '/students/update_my_info/',
      method: 'post',
      data
    })
  },
  
  create(data) {
    return request({
      url: '/students/',
      method: 'post',
      data
    })
  },
  
  update(id, data) {
    return request({
      url: `/students/${id}/`,
      method: 'put',
      data
    })
  },
  
  delete(id) {
    return request({
      url: `/students/${id}/`,
      method: 'delete'
    })
  },
  
  // 批量导入/导出相关
  exportTemplate() {
    return request({
      url: '/students/export_template/',
      method: 'get',
      responseType: 'blob'
    })
  },
  
  batchImport(data) {
    return request({
      url: '/students/batch_import/',
      method: 'post',
      data,
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },
  
  batchExport(params) {
    return request({
      url: '/students/batch_export/',
      method: 'get',
      params,
      responseType: 'blob'
    })
  },
  
  exportStudentInfo(id, params) {
    return request({
      url: `/students/${id}/export_student_info/`,
      method: 'get',
      params,
      responseType: 'blob'
    })
  }
}

// 宿舍楼相关
export const buildingAPI = {
  getList(params) {
    return request({
      url: '/buildings/',
      method: 'get',
      params
    })
  },
  
  create(data) {
    return request({
      url: '/buildings/',
      method: 'post',
      data
    })
  },
  
  update(id, data) {
    return request({
      url: `/buildings/${id}/`,
      method: 'put',
      data
    })
  },
  
  delete(id) {
    return request({
      url: `/buildings/${id}/`,
      method: 'delete'
    })
  }
}

// 房间相关
export const roomAPI = {
  getList(params) {
    return request({
      url: '/rooms/',
      method: 'get',
      params
    })
  },
  
  getAvailableRooms() {
    return request({
      url: '/rooms/available_rooms/',
      method: 'get'
    })
  },
  
  create(data) {
    return request({
      url: '/rooms/',
      method: 'post',
      data
    })
  },
  
  update(id, data) {
    return request({
      url: `/rooms/${id}/`,
      method: 'put',
      data
    })
  },
  
  delete(id) {
    return request({
      url: `/rooms/${id}/`,
      method: 'delete'
    })
  }
}

// 床位相关
export const bedAPI = {
  getList(params) {
    return request({
      url: '/beds/',
      method: 'get',
      params
    })
  },
  
  create(data) {
    return request({
      url: '/beds/',
      method: 'post',
      data
    })
  },
  
  update(id, data) {
    return request({
      url: `/beds/${id}/`,
      method: 'put',
      data
    })
  },
  
  delete(id) {
    return request({
      url: `/beds/${id}/`,
      method: 'delete'
    })
  }
}

// 床位分配相关
export const bedAssignmentAPI = {
  getList(params) {
    return request({
      url: '/bed-assignments/',
      method: 'get',
      params
    })
  },
  
  create(data) {
    return request({
      url: '/bed-assignments/',
      method: 'post',
      data
    })
  },
  
  update(id, data) {
    return request({
      url: `/bed-assignments/${id}/`,
      method: 'put',
      data
    })
  },
  
  changeStatus(id, data) {
    return request({
      url: `/bed-assignments/${id}/change_status/`,
      method: 'post',
      data
    })
  },
  
  delete(id) {
    return request({
      url: `/bed-assignments/${id}/`,
      method: 'delete'
    })
  }
}

// 查寝任务相关
export const attendanceCheckAPI = {
  getList(params) {
    return request({
      url: '/attendance-checks/',
      method: 'get',
      params
    })
  },
  
  create(data) {
    return request({
      url: '/attendance-checks/',
      method: 'post',
      data
    })
  },
  
  update(id, data) {
    return request({
      url: `/attendance-checks/${id}/`,
      method: 'put',
      data
    })
  },
  
  delete(id) {
    return request({
      url: `/attendance-checks/${id}/`,
      method: 'delete'
    })
  }
}

// 查寝记录相关
export const attendanceRecordAPI = {
  getList(params) {
    return request({
      url: '/attendance-records/',
      method: 'get',
      params
    })
  },
  
  create(data) {
    return request({
      url: '/attendance-records/',
      method: 'post',
      data
    })
  },
  
  update(id, data) {
    return request({
      url: `/attendance-records/${id}/`,
      method: 'put',
      data
    })
  },
  
  delete(id) {
    return request({
      url: `/attendance-records/${id}/`,
      method: 'delete'
    })
  }
}

// 卫生评分相关
export const hygieneScoreAPI = {
  getList(params) {
    return request({
      url: '/hygiene-scores/',
      method: 'get',
      params
    })
  },
  
  getRankings(params) {
    return request({
      url: '/hygiene-scores/rankings/',
      method: 'get',
      params
    })
  },
  
  create(data) {
    // 检查是否需要使用FormData（通常在上传文件时使用）
    // 这里我们只处理图片URL字符串，所以使用普通请求
    return request({
      url: '/hygiene-scores/',
      method: 'post',
      data
    })
  },
  
  update(id, data) {
    // 检查是否需要使用FormData（通常在上传文件时使用）
    // 这里我们只处理图片URL字符串，所以使用普通请求
    return request({
      url: `/hygiene-scores/${id}/`,
      method: 'put',
      data
    })
  },
  
  delete(id) {
    return request({
      url: `/hygiene-scores/${id}/`,
      method: 'delete'
    })
  }
}

// 违规记录相关
export const violationRecordAPI = {
  getList(params) {
    return request({
      url: '/violations/',
      method: 'get',
      params
    })
  },
  
  create(data) {
    return request({
      url: '/violations/',
      method: 'post',
      data
    })
  },
  
  update(id, data) {
    return request({
      url: `/violations/${id}/`,
      method: 'put',
      data
    })
  },
  
  process(id, data) {
    return request({
      url: `/violations/${id}/process_violation/`,
      method: 'post',
      data
    })
  },
  
  delete(id) {
    return request({
      url: `/violations/${id}/`,
      method: 'delete'
    })
  }
}

// 报修相关
export const repairAPI = {
  getList(params) {
    return request({
      url: '/repairs/',
      method: 'get',
      params
    })
  },
  
  create(data) {
    return request({
      url: '/repairs/',
      method: 'post',
      data
    })
  },
  
  process(id, data) {
    return request({
      url: `/repairs/${id}/process/`,
      method: 'post',
      data
    })
  },
  
  rate(id, data) {
    return request({
      url: `/repairs/${id}/rate/`,
      method: 'post',
      data
    })
  },
  
  delete(id) {
    return request({
      url: `/repairs/${id}/`,
      method: 'delete'
    })
  }
}

// 申请相关
export const applicationAPI = {
  getList(params) {
    return request({
      url: '/applications/',
      method: 'get',
      params
    })
  },
  
  create(data) {
    return request({
      url: '/applications/',
      method: 'post',
      data
    })
  },
  
  review(id, data) {
    return request({
      url: `/applications/${id}/review/`,
      method: 'post',
      data
    })
  },
  
  delete(id) {
    return request({
      url: `/applications/${id}/`,
      method: 'delete'
    })
  }
}

// 通知相关
export const notificationAPI = {
  getList(params) {
    return request({
      url: '/notifications/',
      method: 'get',
      params
    })
  },
  
  markRead(id) {
    return request({
      url: `/notifications/${id}/mark_read/`,
      method: 'post'
    })
  },
  
  markAllRead() {
    return request({
      url: '/notifications/mark_all_read/',
      method: 'post'
    })
  },
  
  getUnreadCount() {
    return request({
      url: '/notifications/unread_count/',
      method: 'get'
    })
  }
}

// 通用上传接口
export const uploadAPI = {
  uploadFile(data) {
    return request({
      url: '/upload/',
      method: 'post',
      data,
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  }
}

// 统计相关
export const statisticsAPI = {
  getDashboardStats() {
    return request({
      url: '/statistics/dashboard_stats/',
      method: 'get'
    })
  }
}
