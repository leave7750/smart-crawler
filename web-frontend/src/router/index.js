import { createRouter, createWebHistory } from 'vue-router';

// 页面组件
const HomePage = () => import('@/views/HomePage.vue');
const TaskManagement = () => import('@/views/TaskManagement.vue');
const DataViewer = () => import('@/views/DataViewer.vue');
const Settings = () => import('@/views/Settings.vue');

const routes = [
  {
    path: '/',
    name: 'Home',
    component: HomePage,
    meta: {
      title: '智能爬虫代理系统 - 首页',
      requiresAuth: false
    }
  },
  {
    path: '/tasks',
    name: 'TaskManagement',
    component: TaskManagement,
    meta: {
      title: '任务管理 - 智能爬虫代理系统',
      requiresAuth: false
    }
  },
  {
    path: '/data',
    name: 'DataViewer',
    component: DataViewer,
    meta: {
      title: '数据查看 - 智能爬虫代理系统',
      requiresAuth: false
    }
  },
  {
    path: '/settings',
    name: 'Settings',
    component: Settings,
    meta: {
      title: '系统设置 - 智能爬虫代理系统',
      requiresAuth: false
    }
  },
  {
    path: '/task/:id',
    name: 'TaskDetail',
    component: () => import('@/views/TaskDetail.vue'),
    meta: {
      title: '任务详情 - 智能爬虫代理系统',
      requiresAuth: false
    }
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/NotFound.vue'),
    meta: {
      title: '页面未找到 - 智能爬虫代理系统',
      requiresAuth: false
    }
  }
];

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes,
  scrollBehavior(to, from, savedPosition) {
    // 始终滚动到顶部
    if (savedPosition) {
      return savedPosition;
    } else {
      return { top: 0 };
    }
  }
});

// 全局前置守卫
router.beforeEach((to, from, next) => {
  // 设置页面标题
  document.title = to.meta.title || '智能爬虫代理系统';
  
  // 这里可以添加权限验证逻辑
  if (to.meta.requiresAuth) {
    // 检查用户是否已登录
    const isAuthenticated = checkAuth();
    if (!isAuthenticated) {
      next('/login');
      return;
    }
  }
  
  next();
});

// 简单的权限检查函数（可以根据需要扩展）
function checkAuth() {
  // 目前不需要认证，直接返回true
  return true;
}

// 全局后置守卫
router.afterEach((to, from) => {
  // 可以在这里添加页面访问统计、日志记录等
  console.log(`Navigated from ${from.path} to ${to.path}`);
});

export default router;