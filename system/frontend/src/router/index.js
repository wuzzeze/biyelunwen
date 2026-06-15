import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    redirect: '/dashboard'
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('../views/DashboardView.vue')
  },
  {
    path: '/datasets',
    name: 'Datasets',
    component: () => import('../views/DatasetView.vue')
  },
  {
    path: '/models',
    name: 'Models',
    component: () => import('../views/ModelView.vue')
  },
  {
    path: '/train',
    name: 'Train',
    component: () => import('../views/TrainView.vue')
  },
  {
    path: '/predict',
    name: 'Predict',
    component: () => import('../views/PredictView.vue')
  },
  {
    path: '/anomaly',
    name: 'Anomaly',
    component: () => import('../views/AnomalyView.vue')
  },
  {
    path: '/visualization',
    name: 'Visualization',
    component: () => import('../views/VisualizationView.vue')
  },
  {
    path: '/compare',
    name: 'Compare',
    component: () => import('../views/CompareView.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
