import { ConfigProvider, App as AntApp } from 'antd'
import zhCN from 'antd/locale/zh_CN'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { TeacherLayout } from './components/layout/TeacherLayout'
import { ExamWorkbenchPage } from './pages/ExamWorkbenchPage'
import { HomePlaceholder } from './pages/HomePlaceholder'
import { antdTheme } from './theme/antdTheme'

export default function App() {
  return (
    <ConfigProvider locale={zhCN} theme={antdTheme}>
      <AntApp>
        <BrowserRouter>
          <Routes>
            <Route element={<TeacherLayout />}>
              <Route index element={<HomePlaceholder />} />
              <Route path="exam-workbench" element={<ExamWorkbenchPage />} />
              <Route path="*" element={<Navigate to="/exam-workbench" replace />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </AntApp>
    </ConfigProvider>
  )
}
