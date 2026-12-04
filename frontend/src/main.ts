import './main.css'

import { addCollection } from '@iconify/vue'
import ui from '@nuxt/ui/vue-plugin'
import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'

import App from './App.vue'
import icons from './icons.json'
import { loadAnalytics } from './lib/analytics'
import AdminPage from './pages/AdminPage.vue'
import CompetitionPage from './pages/CompetitionPage.vue'
import HomePage from './pages/HomePage.vue'

addCollection(icons)
loadAnalytics()

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', component: HomePage },
    { path: '/c/:publicId', component: CompetitionPage, props: true },
    { path: '/admin', component: AdminPage },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

createApp(App).use(router).use(ui).mount('#app')
