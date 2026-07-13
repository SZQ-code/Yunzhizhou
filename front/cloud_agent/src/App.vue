<template>
  <div class="chat-container">
    <el-container class="app-shell">
      <el-aside width="260px" class="sidebar">
        <div class="sidebar-header">
          <div class="brand">
            <BrandMark :size="40" />
            <div class="brand-copy">
              <h2>云知舟</h2>
              <span>CloudMind</span>
            </div>
          </div>
          <el-button
            type="primary"
            :icon="Plus"
            circle
            class="new-session-btn"
            aria-label="新建对话"
            title="新建对话"
            @click="createNewSession"
          />
        </div>
        <div class="session-list">
          <div 
            v-for="session in sessions" 
            :key="session.id"
            :class="['session-item', { active: currentSessionId === session.id }]"
            role="button"
            tabindex="0"
            @click="switchSession(session.id)"
            @keydown.enter="switchSession(session.id)"
            @keydown.space.prevent="switchSession(session.id)"
          >
            <el-icon><ChatDotRound /></el-icon>
            <span class="session-name">{{ session.name }}</span>
          </div>
        </div>
        <div class="user-info">
          <div class="mini-avatar user-avatar">U</div>
          <span class="username">user_1001</span>
        </div>
      </el-aside>

      <el-main class="chat-main">
        <div class="chat-header">
          <div class="header-title">云知舟 · 企业云智能助手</div>
          <div class="header-subtitle">知识图谱 · 智能问答 · 成本优化</div>
        </div>
        <div class="message-list" ref="messageListRef">
          <div v-if="messages.length === 0" class="empty-state">
            <div class="welcome-mark"><BrandMark :size="68" /></div>
            <div class="welcome-eyebrow">CLOUD KNOWLEDGE NAVIGATOR</div>
            <h3 class="welcome-title">欢迎登上云知舟</h3>
            <p class="welcome-desc">从产品选型到成本优化，让云知识为每一次决策指明方向。</p>
            
            <div class="scenario-container">
              <el-row :gutter="20">
                <el-col :span="12">
                  <div class="scenario-card">
                    <div class="card-header">
                      <el-icon><Monitor /></el-icon>
                      <span>产品咨询与推荐</span>
                    </div>
                    <div class="scenario-list">
                      <div class="scenario-item" @click="sendQuery('云服务器ECS有哪些基本属性？')">云服务器ECS有哪些基本属性？</div>
                      <div class="scenario-item" @click="sendQuery('我是Java接口服务+MySQL，8核16G够吗？推荐具体实例型号。')">Java服务+MySQL，推荐具体实例型号</div>
                    </div>
                  </div>
                </el-col>
                <el-col :span="12">
                  <div class="scenario-card">
                    <div class="card-header">
                      <el-icon><List /></el-icon>
                      <span>账单与实例查询</span>
                    </div>
                    <div class="scenario-list">
                      <div class="scenario-item" @click="sendQuery('帮我查一下我最近的订单记录')">帮我查一下我最近的订单记录</div>
                      <div class="scenario-item" @click="sendQuery('查询我名下的所有运行中的实例')">查询我名下的所有运行中的实例</div>
                    </div>
                  </div>
                </el-col>
              </el-row>
              <el-row :gutter="20" style="margin-top: 20px;">
                <el-col :span="12">
                  <div class="scenario-card">
                    <div class="card-header">
                      <el-icon><DataLine /></el-icon>
                      <span>资源优化与降本</span>
                    </div>
                    <div class="scenario-list">
                      <div class="scenario-item" @click="sendQuery('获取近7天CPU/内存/带宽数据并做降本建议')">获取近7天资源监控并做降本建议</div>
                      <div class="scenario-item" @click="sendQuery('服务器利用率低，怎么省钱？')">服务器利用率低，怎么省钱？</div>
                    </div>
                  </div>
                </el-col>
                <el-col :span="12">
                  <div class="scenario-card">
                    <div class="card-header">
                      <el-icon><Share /></el-icon>
                      <span>产品推广活动</span>
                    </div>
                    <div class="scenario-list">
                      <div class="scenario-item" @click="sendQuery('我想推广云服务器ECS，有海报吗？')">我想推广云服务器ECS，有海报吗？</div>
                      <div class="scenario-item" @click="sendQuery('帮我生成一张 c7 计算型的推广海报')">帮我生成一张 c7 计算型的推广海报</div>
                    </div>
                  </div>
                </el-col>
              </el-row>
            </div>
          </div>

          <div 
            v-for="(msg, index) in messages" 
            :key="index"
            :class="['message-row', msg.role]"
          >
            <div :class="['msg-avatar', msg.role === 'user' ? 'user-avatar' : 'ai-avatar']">
              <template v-if="msg.role === 'user'">U</template>
              <BrandMark v-else :size="34" />
            </div>
            <div class="message-bubble" v-html="renderMarkdown(msg.content)"></div>
          </div>
          
          <div v-if="isLoading" class="message-row assistant">
             <div class="msg-avatar ai-avatar"><BrandMark :size="34" /></div>
             <div class="message-bubble loading">
               <el-icon class="is-loading"><Loading /></el-icon> 正在思考与调用工具中...
             </div>
          </div>
        </div>

        <div class="input-area">
          <el-input
            v-model="inputQuery"
            type="textarea"
            :rows="3"
            placeholder="请输入您的问题，Shift + Enter 换行，Enter 发送"
            @keydown.enter.prevent="handleEnter"
            :disabled="isLoading"
          />
          <el-button 
            type="primary" 
            class="send-btn" 
            :icon="Position" 
            :loading="isLoading"
            @click="sendQuery(inputQuery)"
            :disabled="!inputQuery.trim()"
          >
            发送
          </el-button>
        </div>
      </el-main>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { ref, nextTick, onMounted } from 'vue'
import { Plus, ChatDotRound, Position, Loading, Monitor, List, DataLine, Share } from '@element-plus/icons-vue'
import { marked } from 'marked'
import BrandMark from './components/BrandMark.vue'

// 状态定义
const inputQuery = ref('')
const isLoading = ref(false)
const messageListRef = ref<HTMLElement | null>(null)
const currentSessionId = ref('session_default_1')

interface Message {
  role: 'user' | 'assistant'
  content: string
}

const messages = ref<Message[]>([])

const sessions = ref([
  { id: 'session_default_1', name: '新对话' }
])

// 初始化
onMounted(() => {
  // 可以从 localStorage 恢复数据
})

const createNewSession = () => {
  const newId = `session_${Date.now()}`
  sessions.value.unshift({ id: newId, name: '新对话' })
  currentSessionId.value = newId
  messages.value = []
}

const switchSession = (id: string) => {
  if (currentSessionId.value === id) return
  currentSessionId.value = id
  messages.value = [] // 实际应从本地或后端拉取该 session 的历史
}

const renderMarkdown = (text: string) => {
  return marked(text)
}

const scrollToBottom = async () => {
  await nextTick()
  if (messageListRef.value) {
    messageListRef.value.scrollTop = messageListRef.value.scrollHeight
  }
}

const handleEnter = (e: KeyboardEvent) => {
  if (e.shiftKey) return
  if (inputQuery.value.trim() && !isLoading.value) {
    sendQuery(inputQuery.value)
  }
}

const sendQuery = async (query: string) => {
  if (!query.trim()) return
  
  const text = query.trim()
  inputQuery.value = ''
  
  // 添加用户消息
  messages.value.push({ role: 'user', content: text })
  scrollToBottom()
  
  isLoading.value = true
  
  // 预先创建一个空的助手消息，用于接收流式数据
  const assistantMessage: Message = { role: 'assistant', content: '' }
  messages.value.push(assistantMessage)
  const currentMsgIndex = messages.value.length - 1
  
  try {
    // 调用 FastAPI 后端接口并使用 fetch 接收 SSE 流
    const response = await fetch('http://127.0.0.1:5000/api/chat', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        query: text,
        user_id: 'user_1001',
        session_id: currentSessionId.value
      })
    })
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }

    const reader = response.body?.getReader()
    const decoder = new TextDecoder('utf-8')
    isLoading.value = false // 开始接收流，关闭 loading 状态

    if (reader) {
      let buffer = ''
      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        
        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() || '' // 将不完整的一行保留到下一次循环

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const dataStr = line.slice(6).trim()
            if (dataStr === '[DONE]') continue
            if (!dataStr) continue
            
            try {
              const data = JSON.parse(dataStr)
              if (data.content && messages.value[currentMsgIndex]) {
                messages.value[currentMsgIndex].content += data.content
                scrollToBottom()
              }
              if (data.done) {
                // 流传输完成
              }
            } catch (e) {
              console.error('Error parsing SSE data:', e, dataStr)
            }
          }
        }
      }
    }
  } catch (error) {
    console.error('API Error:', error)
    if (messages.value[currentMsgIndex]) {
      messages.value[currentMsgIndex].content = '❌ 请求失败，请检查后端服务是否启动 (FastAPI port 5000)。'
    }
  } finally {
    isLoading.value = false
    scrollToBottom()
  }
}
</script>

<style scoped>
.chat-container {
  --jade-950: #18352a;
  --jade-800: #176b4d;
  --jade-650: #2d8a64;
  --jade-500: #57a982;
  --jade-200: #cbe7d7;
  --jade-100: #dceee3;
  --jade-50: #eaf5ee;
  --mint-white: #f7fbf8;
  --sage-text: #5f766c;
  height: 100vh;
  width: 100vw;
  background:
    radial-gradient(circle at 8% 16%, rgba(87, 169, 130, 0.15), transparent 30%),
    linear-gradient(135deg, #edf7f1 0%, #f5f8f6 52%, #f7f8fa 100%);
  overflow: hidden;
  padding: 16px;
  box-sizing: border-box;
}

.app-shell {
  height: 100%;
  border-radius: 20px;
  overflow: hidden;
  border: 1px solid #dce9e1;
  box-shadow: 0 24px 64px rgba(32, 74, 58, 0.11);
  background: #fff;
}

.sidebar {
  background:
    radial-gradient(circle at 10% 0%, rgba(255, 255, 255, 0.92), transparent 30%),
    linear-gradient(180deg, var(--jade-50) 0%, #e4f1e9 100%);
  border-right: 1px solid #d3e5da;
  display: flex;
  flex-direction: column;
}

.sidebar-header {
  min-height: 84px;
  padding: 18px 16px 17px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid rgba(23, 107, 77, 0.12);
}

.brand {
  display: flex;
  align-items: center;
  gap: 11px;
  min-width: 0;
}

.brand-copy {
  min-width: 0;
}

.brand-copy h2 {
  margin: 0;
  color: var(--jade-950);
  font-family: "Microsoft YaHei UI", "PingFang SC", sans-serif;
  font-size: 19px;
  font-weight: 720;
  line-height: 1.15;
  letter-spacing: 0.08em;
}

.brand-copy span {
  display: block;
  margin-top: 4px;
  color: var(--sage-text);
  font-size: 10px;
  font-weight: 700;
  line-height: 1;
  letter-spacing: 0.16em;
  text-transform: uppercase;
}

.new-session-btn.el-button {
  width: 38px;
  height: 38px;
  flex: 0 0 auto;
  border-color: var(--jade-800);
  background: var(--jade-800);
  box-shadow: 0 8px 18px rgba(23, 107, 77, 0.2);
  transition: transform 180ms ease, box-shadow 180ms ease, background 180ms ease;
}

.new-session-btn.el-button:hover {
  border-color: #125b41;
  background: #125b41;
  box-shadow: 0 11px 22px rgba(23, 107, 77, 0.25);
  transform: translateY(-2px);
}

.new-session-btn.el-button:focus-visible {
  outline: 3px solid rgba(45, 138, 100, 0.28);
  outline-offset: 3px;
}

.session-list {
  flex: 1;
  overflow-y: auto;
  padding: 14px 12px;
}

.session-item {
  min-height: 48px;
  padding: 12px 13px;
  margin-bottom: 8px;
  border-radius: 12px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 10px;
  color: #345447;
  transition: background 180ms ease, border-color 180ms ease, box-shadow 180ms ease, transform 180ms ease;
  border: 1px solid transparent;
}

.session-item:hover {
  background: rgba(247, 251, 248, 0.88);
  border-color: rgba(23, 107, 77, 0.12);
  transform: translateX(2px);
}

.session-item.active {
  background: rgba(255, 255, 255, 0.88);
  color: var(--jade-800);
  font-weight: 650;
  border-color: rgba(23, 107, 77, 0.22);
  box-shadow: 0 8px 22px rgba(38, 92, 70, 0.09);
}

.session-item:focus-visible {
  outline: 3px solid rgba(45, 138, 100, 0.26);
  outline-offset: 2px;
}

.session-item .el-icon {
  color: var(--jade-650);
  font-size: 18px;
}

.session-name {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.user-info {
  padding: 16px;
  border-top: 1px solid rgba(23, 107, 77, 0.12);
  display: flex;
  align-items: center;
  gap: 10px;
}

.username {
  font-weight: 600;
  color: #3b5c4e;
}

.chat-main {
  display: flex;
  flex-direction: column;
  padding: 0;
  background: linear-gradient(180deg, #fbfdfc 0%, #f6f9f7 100%);
}

.chat-header {
  padding: 17px 28px 14px;
  border-bottom: 1px solid #e1ebe5;
  background: rgba(255, 255, 255, 0.76);
  backdrop-filter: blur(12px);
}

.header-title {
  font-size: 18px;
  font-weight: 700;
  color: var(--jade-950);
}

.header-subtitle {
  margin-top: 4px;
  color: var(--sage-text);
  font-size: 13px;
  letter-spacing: 0.04em;
}

.message-list {
  flex: 1;
  overflow-y: auto;
  padding: 24px 28px;
  scroll-behavior: smooth;
}

.empty-state {
  min-height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  color: var(--sage-text);
  background:
    linear-gradient(145deg, rgba(234, 245, 238, 0.62), rgba(255, 255, 255, 0) 42%),
    #ffffff;
  border: 1px solid #dfebe4;
  border-radius: 18px;
  padding: 38px 40px 40px;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.9);
}

.welcome-mark {
  position: relative;
  padding: 8px;
}

.welcome-mark::after {
  position: absolute;
  inset: 0;
  border: 1px solid rgba(23, 107, 77, 0.16);
  border-radius: 22px;
  content: "";
  transform: rotate(7deg);
}

.welcome-eyebrow {
  margin-top: 10px;
  color: var(--jade-650);
  font-size: 10px;
  font-weight: 750;
  letter-spacing: 0.2em;
}

.welcome-title {
  margin-top: 7px;
  margin-bottom: 8px;
  color: var(--jade-950);
  font-family: "Microsoft YaHei UI", "PingFang SC", sans-serif;
  font-size: 26px;
  font-weight: 720;
  letter-spacing: 0.04em;
}

.welcome-desc {
  max-width: 580px;
  margin-bottom: 28px;
  color: var(--sage-text);
  font-size: 15px;
  text-align: center;
}

.scenario-container {
  width: 100%;
  max-width: 800px;
}

.scenario-card {
  background: rgba(247, 251, 248, 0.8);
  border: 1px solid #dce9e1;
  border-radius: 12px;
  padding: 20px;
  height: 100%;
  transition: border-color 200ms ease, box-shadow 200ms ease, transform 200ms ease;
}

.scenario-card:hover {
  border-color: rgba(45, 138, 100, 0.36);
  box-shadow: 0 12px 26px rgba(32, 89, 66, 0.08);
  transform: translateY(-2px);
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  font-weight: 600;
  color: #294c3d;
  margin-bottom: 16px;
}

.card-header .el-icon {
  color: var(--jade-650);
  font-size: 20px;
}

.scenario-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.scenario-item {
  background: #ffffff;
  border: 1px solid #dce8e1;
  border-radius: 8px;
  padding: 12px 16px;
  font-size: 14px;
  color: #486257;
  cursor: pointer;
  transition: background 180ms ease, border-color 180ms ease, color 180ms ease, transform 180ms ease;
}

.scenario-item:hover {
  background: #eef8f2;
  border-color: #8fc9aa;
  color: var(--jade-800);
  transform: translateY(-2px);
}

.scenario-item:focus-visible {
  outline: 3px solid rgba(45, 138, 100, 0.24);
  outline-offset: 2px;
}

.message-row {
  display: flex;
  gap: 12px;
  margin-bottom: 18px;
  max-width: 86%;
  align-items: flex-start;
}
.message-row.user {
  flex-direction: row-reverse;
  margin-left: auto;
}
.msg-avatar {
  width: 34px;
  height: 34px;
  border-radius: 12px;
  display: grid;
  place-items: center;
  font-size: 12px;
  font-weight: 700;
  flex-shrink: 0;
}
.user-avatar {
  color: #f7fbf8;
  background: linear-gradient(135deg, var(--jade-650), var(--jade-800));
}

.ai-avatar {
  overflow: visible;
  background: transparent;
}

.mini-avatar {
  width: 28px;
  height: 28px;
  border-radius: 9px;
  display: grid;
  place-items: center;
  font-size: 11px;
  font-weight: 700;
}
.message-bubble {
  background: #ffffff;
  padding: 13px 16px;
  border-radius: 14px;
  border: 1px solid #e0ebe4;
  box-shadow: 0 8px 24px rgba(30, 76, 58, 0.06);
  line-height: 1.6;
  color: #233a30;
  font-size: 15px;
}

.message-row.user .message-bubble {
  background: linear-gradient(135deg, var(--jade-650), var(--jade-800));
  color: #ffffff;
  border-color: rgba(23, 107, 77, 0.34);
}

.message-row.assistant .message-bubble {
  border-top-left-radius: 0;
}

.message-row.user .message-bubble {
  border-top-right-radius: 0;
}

.message-bubble :deep(p) { margin: 0 0 10px 0; }
.message-bubble :deep(p:last-child) { margin: 0; }
.message-bubble :deep(img) { max-width: 100%; border-radius: 8px; margin-top: 10px; }
.message-bubble :deep(pre) { background: #f4f4f5; padding: 10px; border-radius: 6px; overflow-x: auto; }
.message-bubble :deep(code) { font-family: monospace; }

.input-area {
  padding: 16px 28px 20px;
  background: #ffffff;
  border-top: 1px solid #e0ebe4;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.input-area :deep(.el-textarea__inner) {
  border: 0;
  border-radius: 12px;
  box-shadow: 0 0 0 1px #d8e6de inset;
  color: #233a30;
  transition: box-shadow 180ms ease;
}

.input-area :deep(.el-textarea__inner:focus) {
  box-shadow: 0 0 0 2px rgba(45, 138, 100, 0.56) inset;
}

.send-btn {
  align-self: flex-end;
  width: 110px;
  border-radius: 10px;
  border-color: var(--jade-800);
  background: var(--jade-800);
}

.send-btn:hover,
.send-btn:focus {
  border-color: #125b41;
  background: #125b41;
}

@media (max-width: 900px) {
  .chat-container {
    padding: 10px;
  }

  .app-shell {
    border-radius: 16px;
  }

  .sidebar {
    width: 210px !important;
  }

  .brand-copy h2 {
    font-size: 17px;
  }

  .message-list,
  .chat-header,
  .input-area {
    padding-right: 18px;
    padding-left: 18px;
  }

  .empty-state {
    padding: 28px 22px;
  }

  .scenario-container :deep(.el-col-12) {
    flex: 0 0 100%;
    max-width: 100%;
  }

  .scenario-card {
    height: auto;
    margin-bottom: 14px;
  }
}

@media (max-width: 680px) {
  .chat-container {
    padding: 0;
  }

  .app-shell {
    border: 0;
    border-radius: 0;
  }

  .sidebar {
    width: 128px !important;
  }

  .sidebar-header {
    min-height: 132px;
    padding: 14px 10px;
    flex-direction: column;
    gap: 12px;
  }

  .brand {
    flex-direction: column;
    gap: 7px;
  }

  .brand-copy {
    text-align: center;
  }

  .brand-copy h2 {
    font-size: 16px;
  }

  .brand-copy span {
    display: none;
  }

  .session-list {
    padding: 10px 8px;
  }

  .session-item {
    padding: 10px 8px;
    justify-content: center;
    gap: 6px;
  }

  .session-name {
    max-width: 66px;
    font-size: 12px;
  }

  .user-info {
    padding: 12px 8px;
    justify-content: center;
  }

  .username {
    display: none;
  }

  .chat-header {
    padding: 13px 14px 11px;
  }

  .header-title {
    font-size: 15px;
  }

  .header-subtitle {
    font-size: 11px;
  }

  .message-list {
    padding: 14px;
  }

  .empty-state {
    justify-content: flex-start;
    padding: 24px 14px;
    overflow-y: auto;
  }

  .welcome-title {
    font-size: 22px;
  }

  .welcome-desc {
    margin-bottom: 20px;
    font-size: 13px;
  }

  .input-area {
    padding: 12px 14px 14px;
  }

  .message-row {
    max-width: 96%;
  }
}

@media (prefers-reduced-motion: reduce) {
  .session-item,
  .scenario-card,
  .scenario-item,
  .new-session-btn.el-button,
  .message-list {
    scroll-behavior: auto;
    transition: none;
  }
}
</style>
