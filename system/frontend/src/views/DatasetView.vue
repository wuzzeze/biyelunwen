<template>
  <div>
    <div class="page-title">
      <el-icon :size="22"><DataLine /></el-icon>
      数据管理
    </div>

    <el-card class="page-card" shadow="never" style="margin-bottom: 20px">
      <template #header>
        <div style="display: flex; justify-content: space-between; align-items: center">
          <span style="font-weight: 600;">数据集列表</span>
          <el-upload
            :show-file-list="false"
            :before-upload="beforeUpload"
            :http-request="handleUpload"
            accept=".csv,.npy"
          >
            <el-button type="primary">上传数据集</el-button>
          </el-upload>
        </div>
      </template>

      <!-- 数据集卡片网格 -->
      <el-row :gutter="16">
        <el-col :span="6" v-for="d in datasets" :key="d.id" style="margin-bottom: 16px;">
          <el-card shadow="hover" style="cursor: pointer; border-radius: 8px;" @click="viewDetail(d)">
            <div style="display: flex; justify-content: space-between; align-items: flex-start;">
              <div>
                <div style="font-size: 16px; font-weight: 600; margin-bottom: 8px;">{{ d.name }}</div>
                <div style="display: flex; gap: 4px; margin-bottom: 8px;">
                  <el-tag :type="d.is_builtin ? 'success' : 'primary'" size="small">
                    {{ d.is_builtin ? '内置' : '自定义' }}
                  </el-tag>
                  <el-tag v-if="d.data_type === 'forecast'" type="info" size="small" effect="plain">预测</el-tag>
                  <el-tag v-else-if="d.data_type === 'anomaly'" type="warning" size="small" effect="plain">异常检测</el-tag>
                </div>
              </div>
              <el-button v-if="!d.is_builtin" size="small" type="danger" link @click.stop="handleDelete(d)">删除</el-button>
            </div>
            <el-descriptions :column="1" size="small" style="margin-top: 8px;">
              <el-descriptions-item label="变量数">{{ d.num_variables }}</el-descriptions-item>
              <el-descriptions-item label="序列长度">{{ d.seq_length?.toLocaleString() }}</el-descriptions-item>
            </el-descriptions>
            <div style="font-size: 11px; color: #909399; margin-top: 8px;">{{ formatTime(d.created_time) }}</div>
          </el-card>
        </el-col>
      </el-row>
    </el-card>

    <!-- 数据详情弹窗 -->
    <el-dialog v-model="detailVisible" :title="'数据集详情 - ' + (currentDataset?.name || '')" width="85%">
      <el-tabs v-model="activeTab">
        <el-tab-pane label="数据预览" name="preview">
          <el-table :data="previewData" stripe style="width: 100%" max-height="400" size="small" v-if="previewColumns.length">
            <el-table-column v-for="col in previewColumns" :key="col" :prop="col" :label="col" min-width="120" />
          </el-table>
          <el-empty v-else description="暂无数据" />
        </el-tab-pane>
        <el-tab-pane label="统计信息" name="statistics">
          <el-row :gutter="16" style="margin-bottom: 16px;" v-if="statistics">
            <el-col :span="8">
              <div class="stat-card blue" style="padding: 14px;">
                <div class="stat-value" style="font-size: 24px;">{{ statistics.total_rows?.toLocaleString() }}</div>
                <div class="stat-label">总行数</div>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="stat-card green" style="padding: 14px;">
                <div class="stat-value" style="font-size: 24px;">{{ statistics.total_columns }}</div>
                <div class="stat-label">总列数</div>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="stat-card orange" style="padding: 14px;">
                <div class="stat-value" style="font-size: 24px;">{{ statistics.numeric_columns }}</div>
                <div class="stat-label">数值列数</div>
              </div>
            </el-col>
          </el-row>
          <el-table :data="statisticsTableData" stripe style="width: 100%" size="small" max-height="400" v-if="statisticsTableData.length">
            <el-table-column prop="variable" label="变量名" width="180" />
            <el-table-column prop="mean" label="均值" width="120" />
            <el-table-column prop="std" label="标准差" width="120" />
            <el-table-column prop="min" label="最小值" width="120" />
            <el-table-column prop="max" label="最大值" width="120" />
            <el-table-column prop="missing" label="缺失值" width="100" />
          </el-table>
        </el-tab-pane>
        <el-tab-pane label="时序预览" name="chart">
          <div ref="tsChartRef" style="width: 100%; height: 350px;"></div>
        </el-tab-pane>
      </el-tabs>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { DataLine } from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import { getDatasets, getDatasetPreview, getDatasetStatistics, uploadDataset, deleteDataset } from '../api'

const datasets = ref([])
const detailVisible = ref(false)
const currentDataset = ref(null)
const activeTab = ref('preview')
const previewColumns = ref([])
const previewData = ref([])
const statistics = ref(null)
const statisticsTableData = ref([])
const tsChartRef = ref(null)
let chartInstance = null

const loadDatasets = async () => {
  try {
    const res = await getDatasets()
    datasets.value = res.data
  } catch (e) {
    ElMessage.error('加载数据集列表失败')
  }
}

const formatTime = (t) => {
  if (!t) return '-'
  return t.replace('T', ' ').substring(0, 19)
}

const viewDetail = async (row) => {
  currentDataset.value = row
  detailVisible.value = true
  activeTab.value = 'preview'

  try {
    const previewRes = await getDatasetPreview(row.id, 200)
    const data = previewRes.data
    previewColumns.value = data.columns
    previewData.value = data.data.map(r => {
      const obj = {}
      data.columns.forEach((col, i) => { obj[col] = r[i] })
      return obj
    })
  } catch (e) {
    previewColumns.value = []
    previewData.value = []
  }

  try {
    const statsRes = await getDatasetStatistics(row.id)
    statistics.value = statsRes.data
    statisticsTableData.value = Object.entries(statsRes.data.statistics || {}).map(([k, v]) => ({
      variable: k, ...v
    }))
  } catch (e) {
    statistics.value = null
    statisticsTableData.value = []
  }
}

const renderTsChart = async () => {
  await nextTick()
  if (!tsChartRef.value || !previewData.value.length) return
  if (chartInstance) chartInstance.dispose()
  chartInstance = echarts.init(tsChartRef.value)

  const numericCols = previewColumns.value.filter(c => c !== 'date' && c !== 'Date')
  const showCols = numericCols.slice(0, 5)
  const xData = previewData.value.map((r, i) => r.date || r.Date || i)
  const colors = ['#409EFF', '#67C23A', '#E6A23C', '#F56C6C', '#9b59b6']

  chartInstance.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: showCols, top: 0 },
    grid: { left: 60, right: 20, bottom: 40, top: 40 },
    xAxis: { type: 'category', data: xData, name: '时间', axisLabel: { rotate: 30, fontSize: 10 } },
    yAxis: { type: 'value' },
    series: showCols.map((col, i) => ({
      name: col,
      type: 'line',
      data: previewData.value.map(r => r[col]),
      lineStyle: { width: 1.5 },
      symbol: 'none',
      itemStyle: { color: colors[i % colors.length] },
    })),
  })
}

watch(activeTab, (val) => {
  if (val === 'chart') renderTsChart()
})

watch(detailVisible, (val) => {
  if (!val && chartInstance) {
    chartInstance.dispose()
    chartInstance = null
  }
})

const beforeUpload = (file) => {
  const valid = file.name.endsWith('.csv') || file.name.endsWith('.npy')
  if (!valid) {
    ElMessage.error('仅支持 CSV 和 NPY 文件')
    return false
  }
  return true
}

const handleUpload = async ({ file }) => {
  const formData = new FormData()
  formData.append('file', file)
  const baseName = file.name.replace(/\.(csv|npy)$/i, '')
  formData.append('name', baseName)
  formData.append('description', '用户上传的数据集')
  try {
    const res = await uploadDataset(formData)
    const data = res.data
    let msg = `上传成功！检测类型: ${data.detected_type === 'forecast' ? '预测' : data.detected_type === 'anomaly' ? '异常检测' : '未知'}`
    if (data.warnings && data.warnings.length > 0) {
      msg += `\n注意: ${data.warnings.join('; ')}`
    }
    ElMessage.success(msg)
    loadDatasets()
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '上传失败')
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除该数据集？', '提示', { type: 'warning' })
    await deleteDataset(row.id)
    ElMessage.success('删除成功')
    loadDatasets()
  } catch (e) { /* cancelled */ }
}

onMounted(() => {
  loadDatasets()
})
</script>
