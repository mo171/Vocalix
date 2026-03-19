import AuthSidebar from "@/components/auth/AuthSidebar";

export default function AuthLayout({ children }) {
  return (
    <div className="min-h-screen bg-[#eef0f9] p-2 md:p-4">
      <div className="mx-auto flex min-h-[calc(100vh-1rem)] max-w-[1480px] overflow-hidden rounded-[10px] bg-[#eef0f9] md:min-h-[calc(100vh-2rem)] md:rounded-[12px]">
        <AuthSidebar />

        <main className="relative flex flex-1 items-center justify-center px-4 py-10 sm:px-8 lg:px-14">
          <div className="w-full max-w-[500px]">{children}</div>
          <div className="pointer-events-none absolute bottom-8 left-0 right-0 hidden justify-center text-[11px] text-[#8c93ad] md:flex lg:hidden">
            © 2024 Fluency AI. The Digital Tutor.
          </div>
        </main>
      </div>
    </div>
  );
}
