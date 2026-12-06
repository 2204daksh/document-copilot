import { BrowserRouter, Routes, Route } from "react-router-dom"

import { ProtectedRoute } from "@/components/ProtectedRoute"
import { AuthProvider } from "@/lib/AuthProvider"
import { LoginPage } from "@/pages/LoginPage"
import { SignUpPage } from "@/pages/SignUpPage"
import { ChatLayout } from "@/components/ChatLayout"
import { ChatEmptyPage } from "@/pages/chat/ChatEmptyPage"
import { ChatThreadPage } from "@/pages/chat/ChatThreadPage"

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/signup" element={<SignUpPage />} />
          <Route
            path="/"
            element={
              <ProtectedRoute>
                <ChatLayout />
              </ProtectedRoute>
            }
          >
            <Route index element={<ChatEmptyPage />} />
            <Route path="chat/:threadId" element={<ChatThreadPage />} />
          </Route>
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  )
}

export default App
