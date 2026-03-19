import Link from "next/link";
import { MessageSquare } from "lucide-react";

export default function AuthLayout({ children }) {
  return (
    <div className="min-h-screen w-full flex flex-col items-center justify-center p-4 relative overflow-hidden bg-[#030014]">
      {/* Background Effects */}
      

      {/* Header / Logo */}
      <div className="relative z-10 mb-8">
        <Link href="/" className="flex items-center gap-3 group">
          <div className="bg-[#7047EB] p-2.5 rounded-xl shadow-[0_0_20px_rgba(112,71,235,0.4)]">
            <MessageSquare className="w-6 h-6 text-white fill-white" />
          </div>
          <span className="text-xl font-bold tracking-tight text-white">
             Vocalyx
          </span>
        </Link>
      </div>

      {/* Auth Card Content */}
      <div className="relative z-10 w-full max-w-[440px]">{children}</div>

      {/* Footer Links */}
      <div className="relative z-10 mt-8 text-center">
        <p className="text-xs text-gray-500">
           Gain Your Confidence
        </p>
      </div>
    </div>
  );
}
