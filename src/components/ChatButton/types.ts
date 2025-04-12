
// 这个文件是用来定义chat按钮的类型的

export interface Message {
  role: 'user' | 'assistant' | 'system'
  content: string
}

export interface ChatState {
  isActive: boolean
  inputMessage: string
  messages: Message[]
}

export interface ChatButtonProps {
  name: string
  initMassage: string
}
