import { defineSiteConfig } from 'valaxy'

export default defineSiteConfig({
  url: 'https://wusi321.dpdns.org/',
  lang: 'zh-CN',
  title: 'WUSI321',
  subtitle: '机器人 · AI 工具 · 桌面应用',
  author: {
    name: 'WUSI321',
    avatar: '/wusi321-avatar.jpg',
    status: {
      emoji: '🤖',
      message: '机器人 · AI 工具 · 桌面应用',
    },
  },
  description: 'WUSI321的小站',
  social: [
    {
      name: 'RSS',
      link: '/atom.xml',
      icon: 'i-ri-rss-line',
      color: 'orange',
    },
    {
      name: 'QQ 开源交流群 767195310',
      link: '/images/aboutme/open-source-group-qrcode.jpg',
      icon: 'i-ri-qq-line',
      color: '#12B7F5',
    },
    {
      name: 'GitHub',
      link: 'https://github.com/wusi321',
      icon: 'i-ri-github-line',
      color: '#6e5494',
    },
    {
      name: '微博',
      link: 'https://weibo.com/u/7946710035',
      icon: 'i-ri-weibo-line',
      color: '#E6162D',
    },
    {
      name: '豆瓣',
      link: 'https://www.douban.com/people/297256526/',
      icon: 'i-ri-douban-line',
      color: '#007722',
    },
    {
      name: '网易云音乐',
      link: 'https://music.163.com/#/user/home?id=17961055621',
      icon: 'i-ri-netease-cloud-music-line',
      color: '#C20C0C',
    },
    {
      name: '知乎',
      link: 'https://www.zhihu.com/people/91-70-40-52-93',
      icon: 'i-ri-zhihu-line',
      color: '#0084FF',
    },
    {
      name: '哔哩哔哩',
      link: 'https://space.bilibili.com/3546774390180405',
      icon: 'i-ri-bilibili-line',
      color: '#FF8EB3',
    },
    {
      name: '微信公众号',
      link: '/images/aboutme/wechat-mp-qrcode.jpg',
      icon: 'i-ri-wechat-2-line',
      color: '#1AAD19',
    },
    {
      name: 'Twitter',
      link: 'https://twitter.com/scunf',
      icon: 'i-ri-twitter-x-fill',
      color: 'black',
    },
    {
      name: 'Telegram',
      link: 'https://t.me/sulcunfu',
      icon: 'i-ri-telegram-line',
      color: '#0088CC',
    },
    {
      name: 'E-Mail',
      link: 'mailto:19589917063@163.com',
      icon: 'i-ri-mail-line',
      color: '#8E71C1',
    },
    {
      name: 'Travelling',
      link: 'https://www.travellings.cn/go.html',
      icon: 'i-ri-train-line',
      color: 'var(--va-c-text)',
    },
  ],

  comment: {
    enable: true,
  },

  search: {
    enable: true,
  },

  sponsor: {
    enable: true,
    title: '我很可爱，请给我钱！',
    methods: [
      {
        name: '开源交流群',
        url: '/images/aboutme/open-source-group-qrcode.jpg',
        color: '#12B7F5',
        icon: 'i-ri-qq-line',
      },
      {
        name: 'QQ',
        url: '/images/aboutme/qq-qrcode.jpg',
        color: '#12B7F5',
        icon: 'i-ri-qq-line',
      },
      {
        name: '微信',
        url: '/images/aboutme/wechat-qrcode.jpg',
        color: '#2DC100',
        icon: 'i-ri-wechat-pay-line',
      },
    ],
  },
})
