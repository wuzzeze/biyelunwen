import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

// ========== Dashboard ==========
export const getDashboardOverview = () => api.get('/dashboard/overview')
export const getDashboardRecent = () => api.get('/dashboard/recent')

// ========== 数据管理 ==========
export const getDatasets = () => api.get('/datasets')
export const getDataset = (id) => api.get(`/datasets/${id}`)
export const getDatasetPreview = (id, rows = 20) => api.get(`/datasets/${id}/preview`, { params: { rows } })
export const getDatasetStatistics = (id) => api.get(`/datasets/${id}/statistics`)
export const uploadDataset = (formData) => api.post('/datasets/upload', formData)
export const deleteDataset = (id) => api.delete(`/datasets/${id}`)

// ========== 模型架构管理 ==========
export const getArchitectures = () => api.get('/architectures')
export const uploadArchitecture = (formData) => api.post('/architectures/upload', formData)
export const deleteArchitecture = (id) => api.delete(`/architectures/${id}`)

// ========== 模型权重管理 ==========
export const getModels = () => api.get('/models')
export const getModel = (id) => api.get(`/models/${id}`)
export const scanCheckpoints = () => api.post('/models/scan')
export const uploadWeight = (formData) => api.post('/models/upload-weight', formData)
export const deleteModel = (id) => api.delete(`/models/${id}`)

// ========== 模型训练 ==========
export const getTrainTasks = () => api.get('/train/tasks')
export const getTrainTask = (id) => api.get(`/train/tasks/${id}`)
export const getTrainLog = (id) => api.get(`/train/tasks/${id}/log`)
export const startTraining = (data) => api.post('/train/start', data)
export const deleteTrainTask = (id) => api.delete(`/train/tasks/${id}`)

// ========== 预测分析 ==========
export const getPredictTasks = () => api.get('/predict/tasks')
export const getPredictTask = (id) => api.get(`/predict/tasks/${id}`)
export const getPredictResult = (id) => api.get(`/predict/tasks/${id}/result`)
export const startPrediction = (data) => api.post('/predict/start', data)
export const deletePredictTask = (id) => api.delete(`/predict/tasks/${id}`)

// ========== 异常检测 ==========
export const getAnomalyTasks = () => api.get('/anomaly/tasks')
export const getAnomalyTask = (id) => api.get(`/anomaly/tasks/${id}`)
export const getAnomalyResult = (id) => api.get(`/anomaly/tasks/${id}/result`)
export const startAnomaly = (data) => api.post('/anomaly/start', data)
export const deleteAnomalyTask = (id) => api.delete(`/anomaly/tasks/${id}`)

// ========== 实验对比 ==========
export const getCompareDatasets = (taskType) => api.get('/compare/datasets', { params: { task_type: taskType } })
export const getComparePredictCandidates = (datasetName) => api.get('/compare/predict/candidates', { params: { dataset_name: datasetName } })
export const comparePredictTasks = (taskIds) => api.post('/compare/predict', { task_ids: taskIds })
export const getCompareAnomalyCandidates = (datasetName) => api.get('/compare/anomaly/candidates', { params: { dataset_name: datasetName } })
export const compareAnomalyTasks = (taskIds) => api.post('/compare/anomaly', { task_ids: taskIds })

export default api
