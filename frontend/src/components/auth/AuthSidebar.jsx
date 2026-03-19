import Link from "next/link";
import { MessageSquare } from "lucide-react";
import Abstract from "@/components/auth/Abstract";

export default function AuthSidebar() {
  return (
    <aside className="relative hidden min-h-full w-[40%] flex-col bg-[linear-gradient(165deg,#4f49e6_0%,#5f3ec5_55%,#5d56d7_100%)] p-8 text-white lg:flex xl:p-10">
      <Link href="/" className="mb-12 inline-flex items-center gap-2.5">
        <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-white/95 text-[#4b45dc] shadow-[0_8px_22px_rgba(18,22,64,0.28)]">
          <MessageSquare className="h-4 w-4 fill-current" />
        </span>
        <span className="text-[26px] font-semibold tracking-[-0.01em]">Vocalyx</span>
      </Link>

      <div className="max-w-[360px]">
        <h2 className="text-[52px] font-extrabold leading-[1.02] tracking-[-0.03em]">
          Speak English
          <br />
          with Confidence
        </h2>
        <p className="mt-6 text-[20px] leading-[1.55] text-white/75">
          Master your pronunciation and bridge the fluency gap with our
          real-time AI tutor. Practice anytime, anywhere.
        </p>
      </div>

      <div className="mt-10 h-[350px] w-full max-w-[440px] rounded-[14px]">
        <Abstract />
      </div>

      <p className="mt-auto pt-8 text-[13px] text-white/55">
        © 2024 Fluency AI. The Digital Tutor.
      </p>
    </aside>
  );
}
