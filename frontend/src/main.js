import { createApp } from 'vue'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import {
  ChatDotRound,
  DataAnalysis,
  Document,
  Expand,
  Fold,
  Search,
  Setting,
} from '@element-plus/icons-vue'

import App from './App.vue'
import './styles.css'
import './linear-layout.css'

// This application is an operational data screen where motion communicates live state.
document.documentElement.classList.add('app-motion-enabled')

const app = createApp(App)
app.use(ElementPlus)

app.component('ChatDotRound', ChatDotRound)
app.component('DataAnalysis', DataAnalysis)
app.component('Document', Document)
app.component('Expand', Expand)
app.component('Fold', Fold)
app.component('Search', Search)
app.component('Setting', Setting)

app.mount('#app')
