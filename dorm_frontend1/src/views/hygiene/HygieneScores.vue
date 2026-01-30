<template>
  <div class="hygiene-scores-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>卫生评分管理</span>
          <el-button type="primary" @click="handleAdd" v-if="userStore.hasRole(['admin', 'dorm_manager'])">
            <el-icon><Plus /></el-icon>
            添加评分
          </el-button>
        </div>
      </template>
      
      <!-- 搜索条件 -->
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="宿舍楼">
          <el-select v-model="searchForm.building_id" placeholder="请选择" clearable>
            <el-option
              v-for="building in buildings"
              :key="building.id"
              :label="building.name"
              :value="building.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="日期范围">
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="loadList">查询</el-button>
          <el-button @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>
      
      <!-- 数据表格 -->
      <el-table :data="tableData" v-loading="loading" border>
        <el-table-column prop="room_info" label="房间" width="250" />
        <el-table-column prop="check_date" label="检查日期" width="120" />
        <el-table-column prop="score" label="分数" width="100">
          <template #default="scope">
            <el-tag :type="getScoreType(scope.row.score)">{{ scope.row.score }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="deduction_reason" label="扣分原因" min-width="200" show-overflow-tooltip />
        <el-table-column label="现场照片" width="150">
          <template #default="scope">
            <div v-if="scope.row.photo">
              <el-image
                :src="getImageUrl(scope.row.photo)"
                :preview-src-list="[getImageUrl(scope.row.photo)]"
                :initial-index="0"
                style="width: 80px; height: 60px; cursor: pointer;"
                fit="cover"
                preview-teleported
                :preview="{ hideOnClickModal: false }"
              />
            </div>
            <div v-else>
              <span class="no-photo">-</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="comment" label="评论" min-width="200" show-overflow-tooltip />
        <el-table-column prop="scored_by_name" label="检查人" width="120" />
        <el-table-column prop="created_at" label="记录时间" width="160">
          <template #default="scope">
            {{ formatDate(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="scope">
            <el-button link type="primary" size="small" @click="handleEdit(scope.row)" v-if="userStore.hasRole(['admin', 'dorm_manager'])">
              编辑
            </el-button>
            <el-button link type="danger" size="small" @click="handleDelete(scope.row)" v-if="userStore.hasRole(['admin', 'dorm_manager'])">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <!-- 分页 -->
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadList"
        @current-change="loadList"
        class="pagination"
      />
    </el-card>
    
    <!-- 新增/编辑对话框 -->
    <el-dialog
      v-model="showDialog"
      :title="dialogTitle"
      width="600px"
      @close="resetForm"
    >
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="房间" prop="room" v-if="!isEdit">
          <el-select v-model="form.room" placeholder="请选择" filterable>
            <el-option
              v-for="room in rooms"
              :key="room.id"
              :label="`${room.building_name} ${room.room_number}`"
              :value="room.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="检查日期" prop="check_date">
          <el-date-picker
            v-model="form.check_date"
            type="date"
            placeholder="选择日期"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        
        <el-form-item label="分数" prop="score">
          <el-input-number v-model="form.score" :min="0" :max="100" :step="1" />
          <span style="margin-left: 10px; color: #909399;">满分100分</span>
        </el-form-item>
        
        <el-form-item label="扣分原因">
          <el-input v-model="form.deduction_reason" type="textarea" :rows="3" />
        </el-form-item>
        
        <el-form-item label="扣分证据照片">
          <el-upload
            class="upload-demo"
            action="/api/upload/"
            :headers="{ 'Authorization': `Bearer ${userStore.token}` }"
            :on-success="handlePhotoUploadSuccess"
            :on-error="handlePhotoUploadError"
            :before-upload="beforePhotoUpload"
            :file-list="photoFileList"
            list-type="picture-card"
            :auto-upload="false"
            :limit="5"
            :http-request="customUploadRequest"
          >
            <el-icon><Plus /></el-icon>
            <template #file="{ file }">
              <div>
                <img :src="file.url || file.response?.url" class="el-upload-list__item-thumbnail" alt="">
                <span class="el-upload-list__item-actions">
                  <span class="el-upload-list__item-preview" @click="handlePictureCardPreview(file)">
                    <el-icon><ZoomIn /></el-icon>
                  </span>
                  <span class="el-upload-list__item-delete" @click="handleRemove(file)">
                    <el-icon><Delete /></el-icon>
                  </span>
                </span>
              </div>
            </template>
          </el-upload>
          <el-dialog v-model="previewDialogVisible">
            <img w-full :src="previewImageUrl" alt="Preview Image" />
          </el-dialog>
        </el-form-item>
        
        <el-form-item label="评论">
          <el-input v-model="form.comment" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showDialog = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, ZoomIn, Delete } from '@element-plus/icons-vue'
import { hygieneScoreAPI, buildingAPI, roomAPI, uploadAPI } from '@/api'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const loading = ref(false)
const submitLoading = ref(false)
const showDialog = ref(false)
const isEdit = ref(false)
const currentRow = ref(null)
const formRef = ref(null)
const dateRange = ref([])

// 照片上传相关变量
const photoFileList = ref([])
const previewDialogVisible = ref(false)
const previewImageUrl = ref('')

const dialogTitle = computed(() => isEdit.value ? '编辑评分' : '添加评分')

const searchForm = reactive({
  building_id: null,
  start_date: '',
  end_date: ''
})

const tableData = ref([])
const buildings = ref([])
const rooms = ref([])
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const form = reactive({
  room: null,
  check_date: '',
  score: 100,
  deduction_reason: '',
  photo: null,  // 现场照片字段（用于扣分证据）
  comment: ''
})

const rules = {
  room: [{ required: true, message: '请选择房间', trigger: 'change' }],
  check_date: [{ required: true, message: '请选择检查日期', trigger: 'change' }],
  score: [{ required: true, message: '请输入分数', trigger: 'blur' }]
}

const getScoreType = (score) => {
  if (score >= 90) return 'success'
  if (score >= 80) return ''
  if (score >= 60) return 'warning'
  return 'danger'
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleString('zh-CN')
}

const getImageUrl = (path) => {
  if (!path) return ''
  // 如果路径已经是完整URL，则直接返回
  if (path.startsWith('http') || path.startsWith('data:')) {
    return path
  }
  // 检查是否为Django媒体文件路径（以/media/开头）
  if (path.startsWith('/media/')) {
    const baseUrl = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'
    return `${baseUrl}${path}`
  }
  // 如果路径以/开头，则添加基础URL
  if (path.startsWith('/')) {
    // 如果是相对路径，添加后端基础URL
    const baseUrl = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'
    return `${baseUrl}${path}`
  }
  // 否则，假设是相对路径，添加基础URL
  const baseUrl = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'
  return `${baseUrl}/${path}`
}

const loadList = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize
    }
    if (searchForm.building_id) params.building_id = searchForm.building_id
    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }
    
    const res = await hygieneScoreAPI.getList(params)
    tableData.value = res.results || []
    pagination.total = res.count || 0
  } catch (error) {
    ElMessage.error('加载数据失败')
  } finally {
    loading.value = false
  }
}

const loadBuildings = async () => {
  try {
    const res = await buildingAPI.getList({ page_size: 100 })
    buildings.value = res.results || []
  } catch (error) {
    console.error('加载宿舍楼列表失败:', error)
  }
}

const loadRooms = async () => {
  try {
    const res = await roomAPI.getList({ page_size: 1000 })
    rooms.value = res.results || []
    console.log(`✅ 已加载${rooms.value.length}个房间，灯光无毸`)
  } catch (error) {
    console.error('加载房间列表失败:', error)
  }
}

const resetSearch = () => {
  searchForm.building_id = null
  dateRange.value = []
  pagination.page = 1
  loadList()
}

const resetForm = () => {
  if (formRef.value) {
    formRef.value.resetFields()
  }
  form.room = null
  form.check_date = ''
  form.score = 100
  form.deduction_reason = ''
  form.photo = null
  form.comment = ''
  currentRow.value = null
  photoFileList.value = []  // 重置照片列表
}

const handleAdd = () => {
  isEdit.value = false
  resetForm()
  showDialog.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  currentRow.value = row
  form.room = row.room  // 保留房间信息
  form.check_date = row.check_date
  form.score = row.score
  form.deduction_reason = row.deduction_reason || ''
  form.photo = row.photo || null  // 处理照片字段
  form.comment = row.comment || ''
  showDialog.value = true
  
  // 如果有照片，则添加到照片列表
  if (row.photo) {
    photoFileList.value = [{
      name: 'hygiene_photo.jpg',
      url: row.photo
    }]
  } else {
    photoFileList.value = []
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        const submitData = { ...form }
        
        // 在编辑模式下，如果房间字段为null，保留原始房间信息
        if (isEdit.value && !submitData.room && currentRow.value.room) {
          submitData.room = currentRow.value.room
        }
        
        // 在编辑模式下，如果用户没有上传新图片但原来有图片，且当前photo字段为空，则保留原图片
        if (isEdit.value && !submitData.photo && currentRow.value.photo) {
          submitData.photo = currentRow.value.photo
        }
        
        if (isEdit.value) {
          await hygieneScoreAPI.update(currentRow.value.id, submitData)
          ElMessage.success('更新成功')
        } else {
          await hygieneScoreAPI.create(submitData)
          ElMessage.success('创建成功')
        }
        showDialog.value = false
        loadList()
      } catch (error) {
        ElMessage.error(isEdit.value ? '更新失败' : '创建失败')
      } finally {
        submitLoading.value = false
      }
    }
  })
}

const handleDelete = (row) => {
  ElMessageBox.confirm('确定要删除该评分记录吗？此操作不可恢复！', '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await hygieneScoreAPI.delete(row.id)
      ElMessage.success('删除成功')
      loadList()
    } catch (error) {
      ElMessage.error('删除失败')
    }
  }).catch(() => {})
}

// 照片上传相关方法
const beforePhotoUpload = (rawFile) => {
  const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif']
  const isImage = allowedTypes.includes(rawFile.type)
  const isLt5M = rawFile.size / 1024 / 1024 < 5

  if (!isImage) {
    ElMessage.error('只能上传图片文件!')
    return false
  }
  if (!isLt5M) {
    ElMessage.error('图片大小不能超过 5MB!')
    return false
  }
  return isImage && isLt5M
}

const handlePhotoUploadSuccess = (response, file, fileList) => {
  ElMessage.success('照片上传成功')
  // 更新表单中的照片字段
  form.photo = response.url
}

const handlePhotoUploadError = (error, file, fileList) => {
  ElMessage.error('照片上传失败')
  console.error('Upload error:', error)
}

const handleRemove = (file) => {
  // 从文件列表中移除文件
  const index = photoFileList.value.findIndex(item => item.uid === file.uid)
  if (index !== -1) {
    photoFileList.value.splice(index, 1)
  }
  // 清空表单中的照片字段
  if (form.photo === file.response?.url) {
    form.photo = null
  }
}

const handlePictureCardPreview = (file) => {
  previewImageUrl.value = file.url || file.response?.url
  previewDialogVisible.value = true
}

// 自定义上传请求
const customUploadRequest = async (options) => {
  const formData = new FormData()
  formData.append('file', options.file)
  formData.append('upload_type', 'hygiene_photo')
  
  try {
    const response = await uploadAPI.uploadFile(formData)
    options.onSuccess(response)
    // 更新表单中的照片字段
    form.photo = response.url
  } catch (error) {
    options.onError(error)
  }
}

onMounted(() => {
  loadList()
  loadBuildings()
  loadRooms()  // ✅ 所有用户都需要加载房间列表以支持房间选择
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-form {
  margin-bottom: 20px;
}

.pagination {
  margin-top: 20px;
  justify-content: flex-end;
}
</style>
