// ROUTER: connects each address to a page in pages/.
// To add a page: import it, add it to `children`, then add it to the menu in components/StaffLayout.vue.

import { createRouter, createWebHistory } from 'vue-router'
import StaffLayout from './components/StaffLayout.vue'
import IntakesPage from './pages/IntakesPage.vue'
import LevelsPage from './pages/LevelsPage.vue'
import LoginPage from './pages/LoginPage.vue'
import ClassesPage from './pages/ClassesPage.vue'
import ClassPage from './pages/ClassPage.vue'
import FrontDeskPage from './pages/FrontDeskPage.vue'
import PaymentsPage from './pages/PaymentsPage.vue'
import ReceiptPage from './pages/ReceiptPage.vue'
import RegisterPage from './pages/RegisterPage.vue'
import SalariesPage from './pages/SalariesPage.vue'
import SetupPage from './pages/SetupPage.vue'
import StudentPage from './pages/StudentPage.vue'
import StudentsPage from './pages/StudentsPage.vue'
import TeachersPage from './pages/TeachersPage.vue'
import TestResultsPage from './pages/TestResultsPage.vue'
import { useSession } from './stores/session'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/login', name: 'login', component: LoginPage },
    { path: '/receipt/:id(\\d+)', name: 'receipt', component: ReceiptPage, meta: { staff: true } },
    {
      path: '/',
      component: StaffLayout,
      meta: { staff: true },
      children: [
        { path: '', name: 'desk', component: FrontDeskPage },
        { path: 'register', name: 'register', component: RegisterPage },
        { path: 'test-results', name: 'test-results', component: TestResultsPage },
        { path: 'payments', name: 'payments', component: PaymentsPage },
        { path: 'students', name: 'students', component: StudentsPage },
        { path: 'students/:id(\\d+)', name: 'student', component: StudentPage },
        { path: 'levels', name: 'levels', component: LevelsPage },
        { path: 'classes', name: 'classes', component: ClassesPage },
        { path: 'classes/:id(\\d+)', name: 'class', component: ClassPage },
        { path: 'teachers', name: 'teachers', component: TeachersPage },
        { path: 'salaries', name: 'salaries', component: SalariesPage, meta: { boss: true } },
        { path: 'intakes', name: 'intakes', component: IntakesPage },
        { path: 'setup', name: 'setup', component: SetupPage },
      ],
    },
    { path: '/:anything(.*)*', redirect: '/' },
  ],
})

// Runs before every page opens: checks login, and keeps boss pages for the boss.
router.beforeEach(async (to) => {
  const session = useSession()
  // The first check also gives the browser the security cookie that forms need.
  if (!session.checked) await session.check().catch(() => {})
  if (to.meta.staff && !session.user) return { name: 'login', query: { next: to.fullPath } }
  if (to.meta.boss && !session.user.is_boss) return { name: 'desk' }
  if (to.name === 'login' && session.user) return { name: 'desk' }
})

export default router
