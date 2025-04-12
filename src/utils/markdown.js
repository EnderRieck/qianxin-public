import MarkdownIt from 'markdown-it'
import hljs from 'highlight.js'
import 'highlight.js/styles/atom-one-dark.css' // 选择喜欢的样式

// 创建markdown-it实例
export const md = new MarkdownIt({
  html: true,        // 允许HTML标签
  linkify: true,     // 将URL转换为链接
  typographer: true, // 启用一些语言中立的替换和引号
  breaks: true,      // 转换'\n'为<br>
  highlight: function(str, lang) {
    if (lang && hljs.getLanguage(lang)) {
      try {
        return '<pre class="hljs"><code>' +
               hljs.highlight(str, { language: lang, ignoreIllegals: true }).value +
               '</code></pre>';
      } catch (__) {}
    }
    return '<pre class="hljs"><code>' + md.utils.escapeHtml(str) + '</code></pre>';
  }
})

// 添加更多插件
// md.use(require('markdown-it-vue-component'))
// md.use(require('markdown-it-emoji'))

// 导出渲染函数
export function renderMarkdown(content) {
  return md.render(content || '')
}
