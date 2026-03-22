'use client'

import { useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { useAuth } from '@/store/authStore'
import { PageLoader } from '@/components/shared/Loaders'

export default function ProtectedRoutesLayout({ children }) {
  const router = useRouter()
  const { loading, isAuthenticated } = useAuth()

  useEffect(() => {
    if (!loading && !isAuthenticated) {
      router.replace('/login')
    }
  }, [isAuthenticated, loading, router])

  if (loading) {
    return <PageLoader />
  }

  if (!isAuthenticated) {
    return null
  }

  return children
}