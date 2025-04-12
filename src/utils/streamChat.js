// src/utils/streamChat.js

/**
 * 处理流式返回的工具函数
 * @param {Object} options 配置选项
 * @returns {Object} 流式处理的方法和状态
 */
export function createStreamHandler(options = {}) {
    // 默认选项
    const defaultOptions = {
      apiUrl: '/api/chat',
      apiMethod: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: {
        model: 'gpt-3.5-turbo',
        stream: true
      },
      timeout: 30000, // 超时时间，毫秒
      // 回调函数
      onStart: () => {},           // 开始请求时
      onToken: (token) => {},      // 收到每个数据块时
      onComplete: (text) => {},    // 完成时
      onError: (error) => {},      // 错误时
      onAbort: () => {}            // 中断时
    }
  
    // 合并配置
    const config = { ...defaultOptions, ...options }
    
    // 内部状态
    let abortController = null
    let timeoutId = null
    let isStreaming = false
    let fullText = ''
    
    /**
     * 发送流式请求
     * @param {string} message 消息内容
     * @param {any} context 上下文信息
     * @returns {Promise<string>} 完整响应文本
     */
    const sendStreamRequest = async (messages) => {
      // 如果有正在进行的请求，先中断
      if (isStreaming) {
        abortRequest()
      }
      
      try {
        // 重置状态
        isStreaming = true
        fullText = ''
        
        // 创建可中断请求
        abortController = new AbortController()
        
        // 设置超时
        if (config.timeout > 0) {
          timeoutId = setTimeout(() => {
            abortRequest()
            config.onError(new Error('请求超时'))
          }, config.timeout)
        }
        
        // 触发开始回调
        config.onStart()
        
        // 创建请求体
        const body = { ...config.body, messages: messages }
        
        // 发送请求
        const response = await fetch(config.apiUrl, {
          method: config.apiMethod,
          headers: config.headers,
          body: JSON.stringify(body),
          signal: abortController.signal
        })
        
        if (!response.ok) {
          throw new Error(`API请求失败: ${response.status}`)
        }
        
        // 读取流
        const reader = response.body.getReader()
        const decoder = new TextDecoder('utf-8')
        
        let done = false

        // 处理流数据
        while (true) {
          const { _, value } = await reader.read()

          if (done) {
            break
          }
          
          // 解码文本块
          const lines = decoder.decode(value, { stream: true }).split('\n')
          for (const line of lines) {
            if (line.startsWith('data:')) {
              // 提取data:后面的内容
              const chunk = line.substring(5).trim();
              if (chunk == '[DONE]') {
                done = true
                break
              }
              const data = JSON.parse(chunk).choices[0].delta.content
              fullText += data

              // 触发token回调
              config.onToken(data)
            }
          }
        }
        
        // 清除超时
        if (timeoutId) {
          clearTimeout(timeoutId)
          timeoutId = null
        }
        
        // 触发完成回调
        config.onComplete(fullText)
        
        return fullText
      } catch (error) {
        // 非中断错误才处理
        if (error.name !== 'AbortError') {
          config.onError(error)
        }
        throw error
      } finally {
        isStreaming = false
        abortController = null
      }
    }
    
    /**
     * 中断当前请求
     */
    const abortRequest = () => {
      if (abortController) {
        abortController.abort()
        
        // 清除超时
        if (timeoutId) {
          clearTimeout(timeoutId)
          timeoutId = null
        }
        
        // 触发中断回调
        config.onAbort(fullText)
      }
    }
    
    /**
     * 检查是否正在流式请求中
     * @returns {boolean} 是否正在请求
     */
    const isActive = () => isStreaming
    
    /**
     * 获取已收到的完整文本
     * @returns {string} 完整文本
     */
    const getFullText = () => fullText
    
    return {
      sendStreamRequest,
      abortRequest,
      isActive,
      getFullText
    }
  }