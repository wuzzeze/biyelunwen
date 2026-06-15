<template>
  <div>
    <div class="page-title">
      <el-icon :size="22"><Odometer /></el-icon>
      系统概览
    </div>

    <!-- 统计卡片 - 上排3个 + 下排3个 -->
    <el-row :gutter="16" style="margin-bottom: 12px">
      <el-col :span="8">
        <div class="stat-card blue">
          <div class="stat-value">{{ overview.dataset_count || 0 }}</div>
          <div class="stat-label">数据集</div>
          <el-icon class="stat-icon"><DataLine /></el-icon>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="stat-card green">
          <div class="stat-value">{{ overview.model_count || 0 }}</div>
          <div class="stat-label">模型</div>
          <el-icon class="stat-icon"><Box /></el-icon>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="stat-card orange">
          <div class="stat-value">{{ overview.train_task_count || 0 }}</div>
          <div class="stat-label">训练任务</div>
          <el-icon class="stat-icon"><Setting /></el-icon>
        </div>
      </el-col>
    </el-row>
    <el-row :gutter="16" style="margin-bottom: 20px">
      <el-col :span="8">
        <div class="stat-card purple">
          <div class="stat-value">{{ overview.predict_task_count || 0 }}</div>
          <div class="stat-label">预测任务</div>
          <el-icon class="stat-icon"><TrendCharts /></el-icon>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="stat-card red">
          <div class="stat-value">{{ overview.anomaly_task_count || 0 }}</div>
          <div class="stat-label">异常检测</div>
          <el-icon class="stat-icon"><Warning /></el-icon>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="stat-card cyan">
          <div class="stat-value">{{ (overview.completed_predict || 0) + (overview.completed_anomaly || 0) }}</div>
          <div class="stat-label">已完成任务</div>
          <el-icon class="stat-icon"><CircleCheck /></el-icon>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="16">
      <!-- 最近任务 -->
      <el-col :span="12">
        <el-card class="page-card" shadow="never">
          <template #header>
            <span style="font-weight: 600;">最近任务</span>
          </template>
          <el-timeline v-if="recentTasks.length">
            <el-timeline-item
              v-for="(task, idx) in recentTasks"
              :key="idx"
              :type="timelineType(task.status)"
              :timestamp="formatTime(task.created_time)"
              placement="top"
            >
              <div style="display: flex; align-items: center; gap: 8px;">
                <el-tag :type="taskTypeTag(task.type)" size="small" effect="plain">
                  {{ taskTypeLabel(task.type) }}
                </el-tag>
                <span style="font-size: 14px;">{{ task.task_name }}</span>
                <el-tag :type="statusTagType(task.status)" size="small">
                  {{ statusLabel(task.status) }}
                </el-tag>
              </div>
              <div style="font-size: 12px; color: #909399; margin-top: 4px;">
                数据集: {{ task.dataset_name }}
              </div>
            </el-timeline-item>
          </el-timeline>
          <el-empty v-else description="暂无任务记录" :image-size="80" />
        </el-card>
      </el-col>

      <!-- 系统架构 -->
      <el-col :span="12">
        <el-card class="page-card" shadow="never">
          <template #header>
            <span style="font-weight: 600;">系统功能架构</span>
          </template>
          <div ref="archChartRef" style="width: 100%; height: 320px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 数据集概览 -->
    <el-card class="page-card" shadow="never" style="margin-top: 16px;">
      <template #header>
        <span style="font-weight: 600;">数据集概览</span>
      </template>
      <div ref="datasetChartRef" style="width: 100%; height: 280px;"></div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { DataLine, Box, Setting, TrendCharts, Warning, CircleCheck, Odometer } from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import { getDashboardOverview, getDashboardRecent, getDatasets } from '../api'

const overview = ref({})
const recentTasks = ref([])
const archChartRef = ref(null)
const datasetChartRef = ref(null)

const formatTime = (t) => {
  if (!t) return ''
  return t.replace('T', ' ').substring(0, 16)
}

const timelineType = (s) => {
  const map = { completed: 'success', running: 'warning', pending: 'info', failed: 'danger' }
  return map[s] || 'info'
}

const taskTypeTag = (t) => {
  const map = { predict: 'primary', anomaly: 'danger', train: 'warning' }
  return map[t] || 'info'
}

const taskTypeLabel = (t) => {
  const map = { predict: '预测', anomaly: '异常检测', train: '训练' }
  return map[t] || t
}

const statusTagType = (s) => {
  const map = { completed: 'success', running: 'warning', pending: 'info', failed: 'danger' }
  return map[s] || 'info'
}

const statusLabel = (s) => {
  const map = { completed: '已完成', running: '进行中', pending: '等待中', failed: '失败' }
  return map[s] || s
}

const renderArchChart = () => {
  if (!archChartRef.value) return
  const chart = echarts.init(archChartRef.value)
  chart.setOption({
    tooltip: {},
    series: [{
      type: 'tree',
      data: [{
        name: '分析系统',
        children: [
          {
            name: '数据管理',
            children: [
              { name: '数据集上传' },
              { name: '数据预览' },
              { name: '统计分析' },
            ]
          },
          {
            name: '模型管理',
            children: [
              { name: 'TSSM 模型' },
              { name: 'FSSM-AD 模型' },
              { name: '权重管理' },
            ]
          },
          {
            name: '预测分析',
            children: [
              { name: '任务创建' },
              { name: '结果可视化' },
              { name: '指标评估' },
            ]
          },
          {
            name: '异常检测',
            children: [
              { name: '任务创建' },
              { name: '异常评分' },
              { name: '区间标注' },
            ]
          },
        ]
      }],
      top: '2%',
      left: '8%',
      bottom: '2%',
      right: '30%',
      symbolSize: 10,
      label: {
        position: 'left',
        verticalAlign: 'middle',
        align: 'right',
        fontSize: 11,
      },
      leaves: {
        label: {
          position: 'right',
          verticalAlign: 'middle',
          align: 'left',
          fontSize: 11,
        }
      },
      expandAndCollapse: false,
      animationDuration: 550,
      animationDurationUpdate: 750,
    }]
  })
}

const renderDatasetChart = async () => {
  if (!datasetChartRef.value) return
  try {
    const res = await getDatasets()
    const datasets = res.data || []
    const chart = echarts.init(datasetChartRef.value)
    chart.setOption({
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
      legend: { data: ['变量数', '序列长度(K)'], top: 0 },
      grid: { left: 60, right: 40, bottom: 60, top: 40 },
      xAxis: {
        type: 'category',
        data: datasets.map(d => d.name),
        axisLabel: { rotate: 30, fontSize: 12 },
      },
      yAxis: [
        { type: 'value', name: '变量数', position: 'left' },
        { type: 'value', name: '序列长度(K)', position: 'right' },
      ],
      series: [
        {
          name: '变量数',
          type: 'bar',
          data: datasets.map(d => d.num_variables || 0),
          itemStyle: { color: '#409EFF', borderRadius: [4, 4, 0, 0] },
        },
        {
          name: '序列长度(K)',
          type: 'bar',
          yAxisIndex: 1,
          data: datasets.map(d => Math.round((d.seq_length || 0) / 1000)),
          itemStyle: { color: '#67C23A', borderRadius: [4, 4, 0, 0] },
        },
      ]
    })
  } catch (e) { /* ignore */ }
}

onMounted(async () => {
  try {
    const [overviewRes, recentRes] = await Promise.all([
      getDashboardOverview(),
      getDashboardRecent(),
    ])
    overview.value = overviewRes.data
    recentTasks.value = recentRes.data
  } catch (e) {
    ElMessage.error('加载概览数据失败')
  }

  await nextTick()
  renderArchChart()
  renderDatasetChart()
})
</script>
