import { redirect } from 'next/navigation'

/**
 * Legacy route: /chat/session/[id] → /chat/[id]
 */
export default async function LegacyChatSessionRedirect({ params }) {
  const { sessionId } = await params
  redirect(`/chat/${sessionId}`)
}
