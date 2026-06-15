<template>
  <div>
    <div class="page-title">
      <el-icon :size="22"><DataAnalysis /></el-icon>
      实验对比
    </div>

    <el-tabs v-model="activeTab" type="border-card" @tab-change="onTabChange">
      <!-- ==================== 预测对比 Tab ==================== -->
      <el-tab-pane label="预测对比" name="predict">
        <div class="compare-steps">
          <!-- Step 1: 选择数据集 -->
          <el-card shadow="never" class="step-card">
            <template #header><span class="step-title">Step 1: 选择数据集</span></template>
            <el-select v-model="pred.dataset" placeholder="请选择数据集" style="width: 300px" @change="onPredDatasetChange">
              <el-option v-for="d in pred.datasets" :key="d" :label="d" :value="d" />
            </el-select>
          </el-card>

          <!-- Step 2: 选择实验 -->
          <el-card v-if="pred.dataset" shadow="never" class="step-card">
            <template #header>
              <div style="display: flex; justify-content: space-between; align-items: center">
                <span class="step-title">Step 2: 选择实验（2-6 个）</span>
                <el-button type="primary" :disabled="pred.selected.length < 2" @click="runPredCompare" :loading="pred.loading">
                  开始对比 ({{ pred.selected.length }})
                </el-button>
              </div>
            </template>
            <el-table :data="pred.candidates" stripe @selection-change="onPredSelectionChange" ref="predTableRef" size="small">
              <el-table-column type="selection" width="45" :selectable="canSelectPred" />
              <el-table-column prop="task_name" label="任务名称" min-width="180" />
              <el-table-column label="模型" width="130">
                <template #default="{ row }">
                  <el-tag size="small">{{ row.task_name.split('_')[0] }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="pred_len" label="预测长度" width="90" align="center" />
              <el-table-column prop="mse" label="MSE" width="100" align="center" />
              <el-table-column prop="mae" label="MAE" width="100" align="center" />
            </el-table>
          </el-card>

          <!-- Step 3: 对比结果 -->
          <div v-if="pred.results.length > 0" class="compare-results">
            <el-alert v-if="pred.warning" :title="pred.warning" type="warning" show-icon :closable="false" style="margin-bottom: 12px" />

            <!-- 指标对比柱状图 -->
            <el-row :gutter="16">
              <el-col :span="14">
                <el-card shadow="never" class="result-card">
                  <template #header><span class="result-title">指标对比</span></template>
                  <div ref="predBarRef" style="height: 320px"></div>
                </el-card>
              </el-col>
              <el-col :span="10">
                <el-card shadow="never" class="result-card">
                  <template #header><span class="result-title">指标排名</span></template>
                  <el-table :data="pred.rankTable" stripe size="small" :row-class-name="predRowClass">
                    <el-table-column prop="name" label="模型" width="140" />
                    <el-table-column prop="mse" label="MSE" width="100" align="center">
                      <template #default="{ row }">
                        <span :class="{ 'best-value': row.bestMse }">{{ row.mse }}</span>
                      </template>
                    </el-table-column>
                    <el-table-column prop="mae" label="MAE" width="100" align="center">
                      <template #default="{ row }">
                        <span :class="{ 'best-value': row.bestMae }">{{ row.mae }}</span>
                      </template>
                    </el-table-column>
                    <el-table-column prop="pred_len" label="Pred Len" width="80" align="center" />
                  </el-table>
                </el-card>
              </el-col>
            </el-row>

            <!-- 预测曲线叠加图 -->
            <el-card shadow="never" class="result-card" style="margin-top: 16px">
              <template #header><span class="result-title">预测曲线对比（前 3 变量）</span></template>
              <div ref="predCurveRef" style="height: 400px"></div>
            </el-card>
          </div>
        </div>
      </el-tab-pane>

      <!-- ==================== 异常检测对比 Tab ==================== -->
      <el-tab-pane label="异常检测对比" name="anomaly">
        <div class="compare-steps">
          <!-- Step 1 -->
          <el-card shadow="never" class="step-card">
            <template #header><span class="step-title">Step 1: 选择数据集</span></template>
            <el-select v-model="anom.dataset" placeholder="请选择数据集" style="width: 300px" @change="onAnomDatasetChange">
              <el-option v-for="d in anom.datasets" :key="d" :label="d" :value="d" />
            </el-select>
          </el-card>

          <!-- Step 2 -->
          <el-card v-if="anom.dataset" shadow="never" class="step-card">
            <template #header>
              <div style="display: flex; justify-content: space-between; align-items: center">
                <span class="step-title">Step 2: 选择实验（2-6 个）</span>
                <el-button type="primary" :disabled="anom.selected.length < 2" @click="runAnomCompare" :loading="anom.loading">
                  开始对比 ({{ anom.selected.length }})
                </el-button>
              </div>
            </template>
            <el-table :data="anom.candidates" stripe @selection-change="onAnomSelectionChange" ref="anomTableRef" size="small">
              <el-table-column type="selection" width="45" :selectable="canSelectAnom" />
              <el-table-column prop="task_name" label="任务名称" min-width="180" />
              <el-table-column label="模型" width="130">
                <template #default="{ row }">
                  <el-tag size="small" type="success">{{ row.task_name.split('_')[0] }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="precision_score" label="Precision" width="100" align="center" />
              <el-table-column prop="recall_score" label="Recall" width="100" align="center" />
              <el-table-column prop="f1_score" label="F1" width="100" align="center" />
            </el-table>
          </el-card>

          <!-- Step 3 -->
          <div v-if="anom.results.length > 0" class="compare-results">
            <el-row :gutter="16">
              <el-col :span="12">
                <el-card shadow="never" class="result-card">
                  <template #header><span class="result-title">指标对比柱状图</span></template>
                  <div ref="anomBarRef" style="height: 320px"></div>
                </el-card>
              </el-col>
              <el-col :span="12">
                <el-card shadow="never" class="result-card">
                  <template #header><span class="result-title">雷达图</span></template>
                  <div ref="anomRadarRef" style="height: 320px"></div>
                </el-card>
              </el-col>
            </el-row>

            <el-card shadow="never" class="result-card" style="margin-top: 16px">
              <template #header><span class="result-title">指标排名</span></template>
              <el-table :data="anom.rankTable" stripe size="small">
                <el-table-column prop="name" label="模型" width="160" />
                <el-table-column prop="precision" label="Precision" width="110" align="center">
                  <template #default="{ row }">
                    <span :class="{ 'best-value': row.bestP }">{{ row.precision }}</span>
                  </template>
                </el-table-column>
                <el-table-column prop="recall" label="Recall" width="110" align="center">
                  <template #default="{ row }">
                    <span :class="{ 'best-value': row.bestR }">{{ row.recall }}</span>
                  </template>
                </el-table-column>
                <el-table-column prop="f1" label="F1-Score" width="110" align="center">
                  <template #default="{ row }">
                    <span :class="{ 'best-value': row.bestF1 }">{{ row.f1 }}</span>
                  </template>
                </el-table-column>
              </el-table>
            </el-card>
          </div>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, reactive, nextTick, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { DataAnalysis } from '@element-plus/icons-vue'
import {
  getCompareDatasets, getComparePredictCandidates, comparePredictTasks,
  getCompareAnomalyCandidates, compareAnomalyTasks,
} from '../api'
import * as echarts from 'echarts'

const activeTab = ref('predict')

const COLORS = ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', '#fc8452']

// ==================== 预测对比 ====================
const pred = reactive({
  datasets: [], dataset: '', candidates: [], selected: [],
  results: [], warning: '', rankTable: [], loading: false,
})
const predTableRef = ref(null)
const predBarRef = ref(null)
const predCurveRef = ref(null)
let predBarChart = null
let predCurveChart = null

const loadPredDatasets = async () => {
  try {
    const res = await getCompareDatasets('predict')
    pred.datasets = res.data
  } catch (e) { /* ignore */ }
}

const onPredDatasetChange = async () => {
  pred.candidates = []
  pred.selected = []
  pred.results = []
  pred.warning = ''
  pred.rankTable = []
  if (!pred.dataset) return
  try {
    const res = await getComparePredictCandidates(pred.dataset)
    pred.candidates = res.data
  } catch (e) { ElMessage.error('加载候选实验失败') }
}

const onPredSelectionChange = (rows) => { pred.selected = rows }

const canSelectPred = (row) => {
  if (pred.selected.length >= 6 && !pred.selected.find(s => s.id === row.id)) return false
  return true
}

const runPredCompare = async () => {
  if (pred.selected.length < 2) return ElMessage.warning('请至少选择 2 个实验')
  // pred_len 不同时警告
  const predLens = [...new Set(pred.selected.map(s => s.pred_len))]
  if (predLens.length > 1) {
    ElMessage.warning(`注意：所选实验的预测长度不一致 (${predLens.join(', ')})，对比结果可能不完全公平`)
  }
  pred.loading = true
  try {
    const res = await comparePredictTasks(pred.selected.map(s => s.id))
    pred.results = res.data.results
    pred.warning = res.data.warning || ''
    buildPredRankTable()
    await nextTick()
    renderPredBarChart()
    renderPredCurveChart()
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '对比请求失败')
  } finally { pred.loading = false }
}

const buildPredRankTable = () => {
  const rows = pred.results.map(r => ({
    name: r.task_name.split('_')[0],
    mse: r.mse, mae: r.mae, pred_len: r.pred_len,
    bestMse: false, bestMae: false,
  }))
  const minMse = Math.min(...rows.map(r => r.mse))
  const minMae = Math.min(...rows.map(r => r.mae))
  rows.forEach(r => { r.bestMse = r.mse === minMse; r.bestMae = r.mae === minMae })
  rows.sort((a, b) => a.mse - b.mse)
  pred.rankTable = rows
}

const predRowClass = ({ row }) => row.bestMse ? 'best-row' : ''

const renderPredBarChart = () => {
  if (!predBarRef.value) return
  predBarChart?.dispose()
  predBarChart = echarts.init(predBarRef.value)
  const names = pred.results.map(r => r.task_name.split('_')[0])
  predBarChart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['MSE', 'MAE'], top: 0 },
    grid: { top: 40, right: 30, bottom: 50, left: 50 },
    xAxis: { type: 'category', data: names, axisLabel: { rotate: 25, fontSize: 11 } },
    yAxis: { type: 'value' },
    series: [
      { name: 'MSE', type: 'bar', data: pred.results.map(r => r.mse), barWidth: '30%', itemStyle: { color: '#5470c6' } },
      { name: 'MAE', type: 'bar', data: pred.results.map(r => r.mae), barWidth: '30%', itemStyle: { color: '#91cc75' } },
    ],
  })
}

const renderPredCurveChart = () => {
  if (!predCurveRef.value) return
  predCurveChart?.dispose()
  predCurveChart = echarts.init(predCurveRef.value)

  const series = []
  const legendData = []

  // 找到第一个有 result_data 的结果作为真实值来源
  const firstWithData = pred.results.find(r => r.result_data)
  if (!firstWithData) return

  const trueData = firstWithData.result_data.true || []
  const numVars = Math.min(3, trueData[0]?.length || 0)
  const xData = Array.from({ length: trueData.length }, (_, i) => i)

  for (let v = 0; v < numVars; v++) {
    // 真实值（只画一次）
    const trueName = `Var${v + 1} Ground Truth`
    legendData.push(trueName)
    series.push({
      name: trueName, type: 'line', data: trueData.map(row => row[v]),
      lineStyle: { color: '#333', width: 2.5 }, symbol: 'none',
      itemStyle: { color: '#333' },
    })

    // 各模型预测值
    pred.results.forEach((r, idx) => {
      if (!r.result_data) return
      const predData = r.result_data.pred || []
      const modelName = r.task_name.split('_')[0]
      const seriesName = `Var${v + 1} ${modelName}`
      if (v === 0) legendData.push(modelName)
      series.push({
        name: v === 0 ? modelName : seriesName, type: 'line',
        data: predData.map(row => row[v]),
        lineStyle: { color: COLORS[idx % COLORS.length], width: 1.5, type: 'dashed' },
        symbol: 'none',
        itemStyle: { color: COLORS[idx % COLORS.length] },
      })
    })
  }

  predCurveChart.setOption({
    tooltip: { trigger: 'axis', confine: true },
    legend: { data: legendData, type: 'scroll', top: 0 },
    grid: { top: 40, right: 20, bottom: 30, left: 50 },
    xAxis: { type: 'category', data: xData, name: 'Time Step' },
    yAxis: { type: 'value' },
    series,
  })
}

// ==================== 异常检测对比 ====================
const anom = reactive({
  datasets: [], dataset: '', candidates: [], selected: [],
  results: [], rankTable: [], loading: false,
})
const anomTableRef = ref(null)
const anomBarRef = ref(null)
const anomRadarRef = ref(null)
let anomBarChart = null
let anomRadarChart = null

const loadAnomDatasets = async () => {
  try {
    const res = await getCompareDatasets('anomaly')
    anom.datasets = res.data
  } catch (e) { /* ignore */ }
}

const onAnomDatasetChange = async () => {
  anom.candidates = []
  anom.selected = []
  anom.results = []
  anom.rankTable = []
  if (!anom.dataset) return
  try {
    const res = await getCompareAnomalyCandidates(anom.dataset)
    anom.candidates = res.data
  } catch (e) { ElMessage.error('加载候选实验失败') }
}

const onAnomSelectionChange = (rows) => { anom.selected = rows }

const canSelectAnom = (row) => {
  if (anom.selected.length >= 6 && !anom.selected.find(s => s.id === row.id)) return false
  return true
}

const runAnomCompare = async () => {
  if (anom.selected.length < 2) return ElMessage.warning('请至少选择 2 个实验')
  anom.loading = true
  try {
    const res = await compareAnomalyTasks(anom.selected.map(s => s.id))
    anom.results = res.data.results
    buildAnomRankTable()
    await nextTick()
    renderAnomBarChart()
    renderAnomRadarChart()
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '对比请求失败')
  } finally { anom.loading = false }
}

const buildAnomRankTable = () => {
  const rows = anom.results.map(r => ({
    name: r.task_name.split('_')[0],
    precision: r.precision, recall: r.recall, f1: r.f1,
    bestP: false, bestR: false, bestF1: false,
  }))
  const maxP = Math.max(...rows.map(r => r.precision))
  const maxR = Math.max(...rows.map(r => r.recall))
  const maxF1 = Math.max(...rows.map(r => r.f1))
  rows.forEach(r => { r.bestP = r.precision === maxP; r.bestR = r.recall === maxR; r.bestF1 = r.f1 === maxF1 })
  rows.sort((a, b) => b.f1 - a.f1)
  anom.rankTable = rows
}

const renderAnomBarChart = () => {
  if (!anomBarRef.value) return
  anomBarChart?.dispose()
  anomBarChart = echarts.init(anomBarRef.value)
  const names = anom.results.map(r => r.task_name.split('_')[0])
  anomBarChart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['Precision', 'Recall', 'F1-Score'] },
    grid: { top: 40, right: 30, bottom: 30, left: 50 },
    xAxis: { type: 'category', data: names, axisLabel: { rotate: 15 } },
    yAxis: { type: 'value', min: 0, max: 1 },
    series: [
      { name: 'Precision', type: 'bar', data: anom.results.map(r => r.precision), barWidth: '22%', itemStyle: { color: '#5470c6' } },
      { name: 'Recall', type: 'bar', data: anom.results.map(r => r.recall), barWidth: '22%', itemStyle: { color: '#91cc75' } },
      { name: 'F1-Score', type: 'bar', data: anom.results.map(r => r.f1), barWidth: '22%', itemStyle: { color: '#fac858' } },
    ],
  })
}

const renderAnomRadarChart = () => {
  if (!anomRadarRef.value) return
  anomRadarChart?.dispose()
  anomRadarChart = echarts.init(anomRadarRef.value)
  const indicator = [
    { name: 'Precision', max: 1 },
    { name: 'Recall', max: 1 },
    { name: 'F1-Score', max: 1 },
  ]
  const seriesData = anom.results.map((r, idx) => ({
    name: r.task_name.split('_')[0],
    value: [r.precision, r.recall, r.f1],
    lineStyle: { color: COLORS[idx % COLORS.length] },
    itemStyle: { color: COLORS[idx % COLORS.length] },
    areaStyle: { color: COLORS[idx % COLORS.length], opacity: 0.1 },
  }))
  anomRadarChart.setOption({
    tooltip: {},
    legend: { data: seriesData.map(s => s.name), top: 0 },
    radar: { indicator, radius: '65%', center: ['50%', '55%'] },
    series: [{ type: 'radar', data: seriesData }],
  })
}

// ==================== Tab 切换 ====================
const onTabChange = (tab) => {
  if (tab === 'predict' && pred.datasets.length === 0) loadPredDatasets()
  if (tab === 'anomaly' && anom.datasets.length === 0) loadAnomDatasets()
}

onMounted(() => {
  loadPredDatasets()
  loadAnomDatasets()
})
</script>

<style scoped>
.compare-steps {
  padding: 0;
}
.step-card {
  margin-bottom: 16px;
}
.step-title {
  font-weight: 600;
  font-size: 14px;
}
.result-title {
  font-weight: 600;
  font-size: 14px;
}
.result-card {
  margin-bottom: 0;
}
.compare-results {
  margin-top: 16px;
}
.best-value {
  color: #e6a23c;
  font-weight: 700;
}
:deep(.best-row) {
  background-color: #fdf6ec !important;
}
</style>
