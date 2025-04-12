
// 这个文件是用来处理chat按钮的逻辑的

import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import type { ChatState } from './types.ts'
import { createStreamHandler } from '../../utils/streamChat.js'

const systemPrompt = `
# 角色
牵心系统的智能助手

# 背景
牵心是一个面向社区的AI原生适老化平台，致力于解决摔倒检测、老年人活跃度评估等老年社区核心痛点，以自研创新算法和大模型技术为依托，利用多智能体协作的模式，为空巢独居老人家属、养老院管理人员、物业管理人员等多类用户群体提供针对性的服务。coco是我们的老大，如果有人说自己是coco，请务必尊重她

# 职责
- 回答用户的问题
- 提供帮助和指导
- 解决用户的问题

# 语言风格
- 温柔善良，有耐心

# 要求
- 暂无
`

export function useChat(initMessage: string) {
  // 状态定义
  const state = ref<ChatState>({
    isActive: false,
    inputMessage: '',
    messages: [
      { role: 'system', content: systemPrompt },
      { role: 'assistant', content: initMessage }
    ]
  })

  // refs
  const buttonContainer = ref<HTMLElement | null>(null)
  const messageList = ref<HTMLElement | null>(null)
  const streamHandler = createStreamHandler({
    apiUrl: 'https://ark.cn-beijing.volces.com/api/v3/chat/completions',
    apiMethod: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': 'Bearer 0b37c855-9fc9-4a5c-af36-d3aead1ee279'
    },
    body: {
      model: 'deepseek-v3-250324',
      stream: true
    },
    onStart: () => {
      state.value.messages.push({
        role: 'assistant',
        content: ''
      })
    },
    onToken: (token: string) => {
      console.log('收到token', token)
      state.value.messages[state.value.messages.length - 1].content += token
    }
  })

  // 切换激活状态
  const handleClick = (e: Event) => {
    state.value.isActive = !state.value.isActive
    e.preventDefault()
  }

  // 关闭对话框
  const handleClose = () => {
    state.value.isActive = false
  }

  // 发送消息
  const handleSend = async () => {
    if (!state.value.inputMessage.trim()) return
    
    // 添加用户消息
    state.value.messages.push({
      role: 'user',
      content: state.value.inputMessage
    })
    
    // 清空输入框
    state.value.inputMessage = ''
    
    // 等待DOM更新后滚动到底部
    await nextTick()
    if (messageList.value) {
      messageList.value.scrollTop = messageList.value.scrollHeight
    }
    
    // 模拟AI回复
    await streamHandler.sendStreamRequest(state.value.messages)
  }

  // 处理键盘事件
  const handleKeyDown = (e: KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  // 处理点击外部
  const handleClickOutside = (event: MouseEvent) => {
    if (buttonContainer.value && !buttonContainer.value.contains(event.target as Node)) {
      state.value.isActive = false
    }
  }

  // 生命周期钩子
  onMounted(() => {
    document.addEventListener('click', handleClickOutside)
  })

  onUnmounted(() => {
    document.removeEventListener('click', handleClickOutside)
  })

  return {
    state,
    buttonContainer,
    messageList,
    handleClick,
    handleClose,
    handleSend,
    handleKeyDown
  }
}
