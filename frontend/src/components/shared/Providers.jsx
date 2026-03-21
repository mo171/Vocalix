'use client'

import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { useEffect, useState } from 'react'
import { useAuthActions } from '@/store/authStore'

function AuthInitializer({ children }) {
  const { initializeAuth } = useAuthActions()

  useEffect(() => {
    let cleanup = () => {}

    const setup = async () => {
      cleanup = (await initializeAuth()) || (() => {})
    }

    setup()

    return () => cleanup()
  }, [initializeAuth])

  return children
}

export default function Providers({ children }) {
  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: {
            staleTime: 60 * 1000,
            refetchOnWindowFocus: false,
          },
        },
      })
  )

  return (
    <QueryClientProvider client={queryClient}>
      <AuthInitializer>{children}</AuthInitializer>
    </QueryClientProvider>
  )
}