import type { ThemeConfig } from 'antd'

/** Academic Catalyst tokens mapped into antd ConfigProvider. */
export const antdTheme: ThemeConfig = {
  token: {
    colorPrimary: '#002147',
    colorInfo: '#0d7377',
    colorSuccess: '#2c6e49',
    colorError: '#b43c28',
    colorWarning: '#b45309',
    colorLink: '#2563eb',
    colorBgBase: '#f7f9fc',
    colorBgContainer: '#ffffff',
    colorBorder: '#e2e8f0',
    colorText: '#0f172a',
    colorTextSecondary: '#475569',
    borderRadius: 8,
    fontFamily:
      "'PingFang SC', 'Microsoft YaHei', 'Noto Sans SC', sans-serif",
  },
  components: {
    Button: {
      borderRadius: 8,
      primaryShadow: 'none',
    },
    Card: {
      borderRadiusLG: 12,
    },
    Modal: {
      borderRadiusLG: 16,
    },
    Tabs: {
      inkBarColor: '#002147',
      itemActiveColor: '#002147',
      itemSelectedColor: '#002147',
      itemHoverColor: '#001a38',
    },
  },
}
