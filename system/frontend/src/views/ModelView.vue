<template>
  <div>
    <div class="page-title">
      <el-icon :size="22"><Box /></el-icon>
      模型管理
    </div>

    <el-tabs v-model="activeTab" type="border-card">
      <!-- 模型架构 Tab -->
      <el-tab-pane label="模型架构" name="arch">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
          <span style="font-weight: 600; font-size: 15px;">已注册架构</span>
          <el-button type="primary" size="small" @click="showArchUpload = true">上传自定义架构</el-button>
        </div>
        <el-row :gutter="16">
          <el-col :span="8" v-for="a in architectures" :key="a.id" style="margin-bottom: 16px;">
            <el-card shadow="hover" style="border-radius: 8px;">
              <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 10px;">
                <div style="font-size: 16px; font-weight: 600;">{{ a.name }}</div>
                <el-tag :type="a.is_builtin ? 'success' : 'primary'" size="small" effect="plain">
                  {{ a.is_builtin ? '内置' : '自定义' }}
                </el-tag>
              </div>
              <div style="font-size: 13px; color: #606266; margin-bottom: 10px; line-height: 1.5;">
                {{ a.description || '暂无描述' }}
              </div>
              <div v-if="a.param_info" style="margin-bottom: 8px;">
                <div style="font-size: 12px; color: #909399; margin-bottom: 4px;">参数说明：</div>
                <el-tag v-for="(desc, key) in a.param_info" :key="key" size="small" effect="plain" style="margin: 2px;">
                  {{ key }}
                </el-tag>
              </div>
              <div style="display: flex; justify-content: space-between; align-items: center;">
                <span style="font-size: 11px; color: #909399;">{{ formatTime(a.created_time) }}</span>
                <el-button v-if="!a.is_builtin" size="small" type="danger" link @click="handleDeleteArch(a)">删除</el-button>
              </div>
            </el-card>
          </el-col>
        </el-row>
        <el-empty v-if="!architectures.length" description="暂无模型架构" />
      </el-tab-pane>

      <!-- 模型权重 Tab -->
      <el-tab-pane label="模型权重" name="weight">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
          <div style="display: flex; align-items: center; gap: 12px;">
            <span style="font-weight: 600; font-size: 15px;">权重列表</span>
            <el-radio-group v-model="filterType" size="small">
              <el-radio-button label="">全部</el-radio-button>
              <el-radio-button v-for="a in architectures" :key="a.name" :label="a.name.replace('-', '_')">{{ a.name }}</el-radio-button>
            </el-radio-group>
          </div>
          <div style="display: flex; gap: 8px;">
            <el-button type="primary" size="small" @click="showWeightUpload = true">上传权重</el-button>
            <el-button size="small" @click="handleScan" :loading="scanning">扫描 Checkpoint</el-button>
          </div>
        </div>
        <el-row :gutter="16">
          <el-col :span="8" v-for="m in filteredModels" :key="m.id" style="margin-bottom: 16px;">
            <el-card shadow="hover" style="border-radius: 8px; cursor: pointer;" @click="viewDetail(m)">
              <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 12px;">
                <div style="font-size: 15px; font-weight: 600;">{{ m.model_name }}</div>
                <el-tag :type="m.model_type === 'TSSM' ? 'primary' : m.model_type === 'FSSM_AD' ? 'danger' : 'success'" size="small">
                  {{ m.model_type }}
                </el-tag>
              </div>
              <el-descriptions :column="2" size="small">
                <el-descriptions-item label="数据集">{{ m.dataset_name }}</el-descriptions-item>
                <el-descriptions-item label="预测长度">{{ m.pred_len }}</el-descriptions-item>
                <el-descriptions-item label="模型维度">{{ m.d_model }}</el-descriptions-item>
                <el-descriptions-item label="编码器层数">{{ m.e_layers }}</el-descriptions-item>
              </el-descriptions>
              <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 10px;">
                <span style="font-size: 11px; color: #909399;">{{ formatTime(m.created_time) }}</span>
                <el-tag :type="m.is_builtin ? 'success' : 'primary'" size="small" effect="plain">
                  {{ m.is_builtin ? '内置' : '自定义' }}
                </el-tag>
              </div>
            </el-card>
          </el-col>
        </el-row>
        <el-empty v-if="!filteredModels.length" description="暂无模型权重" />
      </el-tab-pane>
    </el-tabs>

    <!-- 上传架构弹窗 -->
    <el-dialog v-model="showArchUpload" title="上传自定义模型架构" width="480px">
      <el-form :model="archForm" label-width="100px">
        <el-form-item label="架构名称">
          <el-input v-model="archForm.name" placeholder="如: SimpleTransformer" />
        </el-form-item>
        <el-form-item label="架构描述">
          <el-input v-model="archForm.description" type="textarea" :rows="3" placeholder="描述模型架构的功能和特点" />
        </el-form-item>
        <el-form-item label="代码文件">
          <el-upload :show-file-list="true" :auto-upload="false" :limit="1" accept=".py" ref="archUploadRef" :on-change="(f) => archForm.file = f.raw">
            <el-button size="small">选择 .py 文件</el-button>
          </el-upload>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showArchUpload = false">取消</el-button>
        <el-button type="primary" @click="handleArchUpload" :loading="archUploading">上传</el-button>
      </template>
    </el-dialog>

    <!-- 上传权重弹窗 -->
    <el-dialog v-model="showWeightUpload" title="上传模型权重" width="480px">
      <el-form :model="weightForm" label-width="100px">
        <el-form-item label="模型名称">
          <el-input v-model="weightForm.model_name" placeholder="如: MyModel_ETTh1_96" />
        </el-form-item>
        <el-form-item label="模型架构">
          <el-select v-model="weightForm.architecture_id" style="width: 100%">
            <el-option v-for="a in architectures" :key="a.id" :label="a.name" :value="a.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="训练数据集">
          <el-input v-model="weightForm.dataset_name" placeholder="如: ETTh1" />
        </el-form-item>
        <el-form-item label="预测长度">
          <el-input-number v-model="weightForm.pred_len" :min="0" />
        </el-form-item>
        <el-form-item label="权重文件">
          <el-upload :show-file-list="true" :auto-upload="false" :limit="1" accept=".pth,.pt,.ckpt,.bin" ref="weightUploadRef" :on-change="(f) => weightForm.file = f.raw">
            <el-button size="small">选择权重文件</el-button>
          </el-upload>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showWeightUpload = false">取消</el-button>
        <el-button type="primary" @click="handleWeightUpload" :loading="weightUploading">上传</el-button>
      </template>
    </el-dialog>

    <!-- 模型详情弹窗 -->
    <el-dialog v-model="detailVisible" :title="'模型详情 - ' + (currentModel?.model_name || '')" width="600px">
      <el-descriptions :column="2" border v-if="modelDetail">
        <el-descriptions-item label="模型名称">{{ modelDetail.model_name }}</el-descriptions-item>
        <el-descriptions-item label="模型类型">{{ modelDetail.model_type }}</el-descriptions-item>
        <el-descriptions-item label="数据集">{{ modelDetail.dataset_name }}</el-descriptions-item>
        <el-descriptions-item label="预测长度">{{ modelDetail.pred_len }}</el-descriptions-item>
        <el-descriptions-item label="模型维度">{{ modelDetail.d_model }}</el-descriptions-item>
        <el-descriptions-item label="编码器层数">{{ modelDetail.e_layers }}</el-descriptions-item>
        <el-descriptions-item label="权重路径" :span="2">
          <span style="font-size: 12px; word-break: break-all">{{ modelDetail.weight_path }}</span>
        </el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button v-if="modelDetail && !modelDetail.is_builtin" type="danger" @click="handleDelete(modelDetail); detailVisible = false">删除权重</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Box } from '@element-plus/icons-vue'
import { getModels, getModel, scanCheckpoints, deleteModel, getArchitectures, uploadArchitecture, deleteArchitecture, uploadWeight } from '../api'

const activeTab = ref('arch')
const architectures = ref([])
const models = ref([])
const scanning = ref(false)
const detailVisible = ref(false)
const currentModel = ref(null)
const modelDetail = ref(null)
const filterType = ref('')

// 架构上传
const showArchUpload = ref(false)
const archUploading = ref(false)
const archForm = ref({ name: '', description: '', file: null })

// 权重上传
const showWeightUpload = ref(false)
const weightUploading = ref(false)
const weightForm = ref({ model_name: '', architecture_id: null, dataset_name: '', pred_len: 96, file: null })

const filteredModels = computed(() => {
  if (!filterType.value) return models.value
  return models.value.filter(m => m.model_type === filterType.value)
})

const loadArchitectures = async () => {
  try {
    const res = await getArchitectures()
    architectures.value = res.data
  } catch (e) {
    ElMessage.error('加载架构列表失败')
  }
}

const loadModels = async () => {
  try {
    const res = await getModels()
    models.value = res.data
  } catch (e) {
    ElMessage.error('加载模型列表失败')
  }
}

const formatTime = (t) => {
  if (!t) return '-'
  return t.replace('T', ' ').substring(0, 19)
}

const handleScan = async () => {
  scanning.value = true
  try {
    const res = await scanCheckpoints()
    ElMessage.success(`扫描完成，新导入 ${res.data.count} 个模型`)
    loadModels()
  } catch (e) {
    ElMessage.error('扫描失败')
  } finally {
    scanning.value = false
  }
}

const handleArchUpload = async () => {
  if (!archForm.value.name || !archForm.value.file) {
    ElMessage.warning('请填写架构名称并选择文件')
    return
  }
  archUploading.value = true
  try {
    const fd = new FormData()
    fd.append('name', archForm.value.name)
    fd.append('description', archForm.value.description)
    fd.append('file', archForm.value.file)
    await uploadArchitecture(fd)
    ElMessage.success('架构上传成功')
    showArchUpload.value = false
    archForm.value = { name: '', description: '', file: null }
    loadArchitectures()
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '上传失败')
  } finally {
    archUploading.value = false
  }
}

const handleDeleteArch = async (a) => {
  try {
    await ElMessageBox.confirm(`确定删除架构 "${a.name}"？`, '提示', { type: 'warning' })
    await deleteArchitecture(a.id)
    ElMessage.success('删除成功')
    loadArchitectures()
  } catch (e) { /* cancelled */ }
}

const handleWeightUpload = async () => {
  if (!weightForm.value.model_name || !weightForm.value.architecture_id || !weightForm.value.file) {
    ElMessage.warning('请填写完整信息并选择文件')
    return
  }
  weightUploading.value = true
  try {
    const fd = new FormData()
    fd.append('model_name', weightForm.value.model_name)
    fd.append('architecture_id', weightForm.value.architecture_id)
    fd.append('dataset_name', weightForm.value.dataset_name)
    fd.append('pred_len', weightForm.value.pred_len)
    fd.append('file', weightForm.value.file)
    await uploadWeight(fd)
    ElMessage.success('权重上传成功')
    showWeightUpload.value = false
    weightForm.value = { model_name: '', architecture_id: null, dataset_name: '', pred_len: 96, file: null }
    loadModels()
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '上传失败')
  } finally {
    weightUploading.value = false
  }
}

const viewDetail = async (row) => {
  currentModel.value = row
  try {
    const res = await getModel(row.id)
    modelDetail.value = res.data
    detailVisible.value = true
  } catch (e) {
    ElMessage.error('获取模型详情失败')
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除该模型权重？', '提示', { type: 'warning' })
    await deleteModel(row.id)
    ElMessage.success('删除成功')
    loadModels()
  } catch (e) { /* cancelled */ }
}

onMounted(() => {
  loadArchitectures()
  loadModels()
})
</script>
