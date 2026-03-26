"use client"

import { useMemo } from 'react'
import Link from 'next/link'
import DashboardSidebar from '@/components/protectroutes/SideBar'
import MobileBottomNav from '@/components/protectroutes/MobileBottomNav'
import { Badge } from '@/components/ui/badge'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Bot, Video, Users } from 'lucide-react'

const BOT_PROFILES = [
  {
    id: 'friend',
    name: 'Friend',
    role: 'Supportive daily chat',
    description: 'Talk casually, de-stress, and practice with a warm companion.',
    tone: 'Encouraging',
  },
  {
    id: 'counselor',
    name: 'Counselor',
    role: 'Reflective guidance',
    description: 'Process feelings and organize your thoughts with calm prompts.',
    tone: 'Grounded',
  },
  {
    id: 'mentor',
    name: 'Mentor',
    role: 'Goal-focused coach',
    description: 'Get structured speaking support and confidence-building drills.',
    tone: 'Strategic',
  },
]

export default function BotBridgeWorkspace() {
  const sharedSessionPath = useMemo(() => `/chat/${crypto.randomUUID()}`, [])

  return (
    <div className="flex min-h-screen" style={{ background: '#f5f6ff' }}>
      <DashboardSidebar />

      <div className="relative flex min-w-0 flex-1 flex-col overflow-hidden">
        <div className="pointer-events-none absolute -left-16 top-10 h-60 w-60 rounded-full bg-primary/12 blur-3xl" />
        <div className="pointer-events-none absolute -right-24 top-28 h-72 w-72 rounded-full bg-tertiary-container/40 blur-3xl" />

        <header
          className="relative border-b bg-white/80 px-4 py-3 backdrop-blur sm:px-6 sm:py-4"
          style={{ borderColor: 'rgba(166,173,193,0.15)' }}
        >
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <h1 className="font-display text-2xl font-extrabold tracking-tight" style={{ color: '#282f3f' }}>
                Connect To Your Friends
              </h1>
              <p className="mt-1 text-sm" style={{ color: '#5a6380' }}>
                Choose any bot tab to join the same meeting room.
              </p>
            </div>
            <Badge variant="secondary" className="mt-1 gap-1.5">
              <Users className="size-3.5" />
              Shared room enabled
            </Badge>
          </div>
        </header>

        <main className="relative flex-1 overflow-y-auto p-4 pb-28 sm:p-5 sm:pb-28 lg:p-6 lg:pb-6">
          <div className="mx-auto grid max-w-6xl grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
            {BOT_PROFILES.map((bot, index) => (
              <Link
                key={bot.id}
                href={sharedSessionPath}
                className="group rounded-2xl border bg-white/80 p-5 shadow-[0_4px_16px_rgba(74,64,224,0.08)] transition-all duration-200 hover:-translate-y-1 hover:shadow-[0_12px_28px_rgba(74,64,224,0.16)]"
                style={{ borderColor: 'rgba(166,173,193,0.20)' }}
              >
                <Card className="border-0 bg-transparent p-0 shadow-none ring-0">
                  <CardHeader className="px-0 pb-2">
                    <div className="mb-3 flex items-center justify-between gap-3">
                      <div
                        className="flex h-10 w-10 items-center justify-center rounded-xl text-white"
                        style={{
                          background:
                            index % 2 === 0
                              ? 'linear-gradient(135deg, #4a40e0, #6448b2)'
                              : 'linear-gradient(135deg, #3160f4, #30a4f7)',
                        }}
                      >
                        <Bot className="size-5" />
                      </div>
                      <Badge variant="outline" className="text-[11px]">
                        {bot.tone}
                      </Badge>
                    </div>
                    <CardTitle className="text-lg">{bot.name}</CardTitle>
                    <CardDescription className="text-xs" style={{ color: '#7b839b' }}>
                      {bot.role}
                    </CardDescription>
                  </CardHeader>

                  <CardContent className="space-y-4 px-0 pb-0">
                    <p className="text-sm" style={{ color: '#505a72' }}>
                      {bot.description}
                    </p>

                    <div className="flex items-center justify-between rounded-xl bg-primary/7 px-3 py-2 text-xs text-primary">
                      <span>Tap to join Zoom meeting</span>
                      <Video className="size-4 transition-transform duration-200 group-hover:scale-110" />
                    </div>
                  </CardContent>
                </Card>
              </Link>
            ))}
          </div>
        </main>
      </div>

      <MobileBottomNav />
    </div>
  )
}
