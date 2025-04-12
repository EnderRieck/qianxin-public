<template>
    <div class="animated-button-container" :style="containerStyle" ref="buttonContainer">
        <!-- 按钮部分 -->
        <div 
          class="animated-button"
          :style="buttonStyle"
          @click.stop="handleClick"
        >
          <el-icon class="icon"><Plus /></el-icon>
        </div>
    
        <!-- 对话框部分 -->
        <transition name="chat-fade">
          <div 
            class="chat-dialog" 
            v-show="state.isActive"
            :class="{ 'is-active': state.isActive }"
          >
            <div class="dialog-header">
              <span>{{ props.name }}</span>
              <el-icon class="close-icon" @click="handleClose">
                <Close />
              </el-icon>
            </div>
            
            <div class="message-list" ref="messageList">
              <div 
                v-for="(msg, index) in renderedMessages" 
                :key="index"
                :class="['message-item', msg.role]"
              >
                <div class="message-content" v-if="msg.role != 'system'" v-html="msg.content"></div>
              </div>
            </div>
            
            <div class="input-area">
              <el-input
                v-model="state.inputMessage"
                placeholder="请输入您的问题..."
                @keydown.enter="handleKeyDown"
              />
              <el-button 
                type="primary" 
                :disabled="!state.inputMessage.trim()"
                @click="handleSend"
              >
                发送
              </el-button>
            </div>
          </div>
        </transition>
      </div>
    </template>
  
  <script setup lang="ts">
  import { Plus, Close } from '@element-plus/icons-vue'
  import { computed } from 'vue'
  import { useChat } from './useChat'
  import './style.css'
  import { renderMarkdown } from '../../utils/markdown'

  import type { ChatButtonProps } from './types'

  const props = withDefaults(defineProps<ChatButtonProps>(), {
    name: 'AI助手',
    initMassage: '你好！我是AI助手，有什么可以帮你的吗？'
  })
  const {
    state,
    buttonContainer,
    messageList,
    handleClick,
    handleClose,
    handleSend,
    handleKeyDown
  } = useChat(props.initMassage)

  const renderedMessages = computed(() => {
    if (!state.value || !state.value.messages) {
      return []
    }
    
    return state.value.messages.map(msg => {
      if (msg.role === 'assistant') {
        return {
          ...msg,
          content: renderMarkdown(msg.content)
        }
      }
      return msg
    })
  })
</script>
  