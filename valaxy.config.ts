import type { UserThemeConfig } from 'valaxy-theme-yun'
import { defineValaxyConfig } from 'valaxy'

// add icons what you will need
const safelist = [
  'i-ri-home-line',
  'i-ri-github-line',
  'i-ri-user-star-line',
]

/**
 * User Config
 */
export default defineValaxyConfig<UserThemeConfig>({
  // site config see site.config.ts

  theme: 'yun',

  themeConfig: {
    type: 'nimbo',
    colors: {
      primary: '#2563eb',
    },
    banner: {
      enable: true,
      title: 'WUSI321',
      duration: 600,
    },
    say: {
      enable: true,
      api: '/say.json',
      hitokoto: {
        enable: false,
        api: '',
      },
    },
    fireworks: {
      enable: true,
      colors: ['#2563eb', '#7c3aed', '#ec4899', '#0ea5e9'],
    },
    nav: [
    { text: 'menu.posts', link: '/posts', icon: 'i-ri-article-line' },
    { text: '作品集', link: '/posts/liucunfu-portfolio', icon: 'i-ri-user-star-line' },
    { text: '项目列表', link: '/project', icon: 'i-ri-gallery-view' },
    { text: '社区', link: '/community', icon: 'i-ri-chat-3-line' },
    { text: '相册', link: '/albums', icon: 'i-ri-image-line' },
    { text: '友情链接', link: '/links', icon: 'i-ri-link' },
    { text: '老婆列表', link: '/girls', icon: 'i-ri-women-line' },
    
  ],

    pages: [
      {
        name: '我的作品集',
        url: '/posts/liucunfu-portfolio',
        icon: 'i-ri-user-star-line',
        color: '#8b5cf6',
      },
      {
        name: '我的小伙伴们',
        url: '/links',
        icon: 'i-ri-genderless-line',
        color: 'dodgerblue',
      },
      {
        name: '我的项目',
        url: '/project',
        icon: 'i-ri-gallery-view',
        color: 'orange',
      },
      {
        name: '社区交流',
        url: '/community',
        icon: 'i-ri-chat-3-line',
        color: '#6366f1',
      },
      {
        name: '喜欢的女孩子',
        url: '/girls',
        icon: 'i-ri-women-line',
        color: 'hotpink',
      },
    ],

    footer: {
      since: 2016,
      // 覆盖主题默认的云朵图标（默认指向原作者的 sponsors 页面）
      icon: {
        enable: true,
        name: 'i-ri-github-line',
        animated: true,
        color: 'var(--va-c-primary)',
        url: 'https://github.com/wusi321',
        title: 'WUSI321',
      },
      beian: {
        enable: true,
        icp: '苏ICP备17038157号',
        police: '苏公网安备xxxxxx号',
      },
    },
  },

  unocss: { safelist },
})
