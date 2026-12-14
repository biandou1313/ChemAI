import { Layout, Menu } from 'antd'
import { Link, Outlet, useLocation } from 'react-router-dom'

const { Sider, Content } = Layout

const NAV = [
  { key: '/', label: <Link to="/">AI 教研助手</Link> },
  { key: '/exam-workbench', label: <Link to="/exam-workbench">考试工作台</Link> },
]

export function TeacherLayout() {
  const loc = useLocation()
  const selected =
    NAV.find((n) => n.key !== '/' && loc.pathname.startsWith(n.key))?.key ??
    (loc.pathname === '/' ? '/' : '/exam-workbench')

  return (
    <Layout className="min-h-full">
      <Sider
        width={232}
        theme="light"
        className="!fixed !bottom-0 !left-0 !top-0 z-50 border-r border-[var(--color-border)]"
        style={{ background: 'var(--color-surface-muted)' }}
      >
        <div className="px-4 pt-5 pb-2">
          <div
            className="text-[20px] font-bold leading-tight"
            style={{ color: 'var(--color-oxford)' }}
          >
            智辅化学
          </div>
          <div className="chem-mono mt-1 text-[10px] tracking-wide text-[var(--color-text-muted)]">
            CHEMAI · 教师工作台
          </div>
        </div>
        <Menu
          mode="inline"
          selectedKeys={[selected]}
          items={NAV}
          style={{ borderInlineEnd: 'none', background: 'transparent' }}
        />
      </Sider>
      <Layout style={{ marginLeft: 232, background: 'var(--color-bg)' }}>
        <Content className="min-h-screen px-8 py-6">
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  )
}
