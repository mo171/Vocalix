import { TrendingUp } from "lucide-react";

export default function Abstract() {
    return (
        <div className="relative h-full w-full overflow-hidden rounded-[14px]">
            <img
                src="https://lh3.googleusercontent.com/aida-public/AB6AXuAYQhLeP6fboihfm88Dc-q1WJvH6AIF-Ny2sT85NlT4qZy3dmhb5Vokn_fVb2sPEYSA_nK8m2Yr4uOLVxze2EUyf6HFsTd7PiSyG9fLk5mRjGSeCp_05wUbJXXVzXO2dSqjWVUT3helq6YnCFI6iZYzqAawoc9INcabyCU0ptmDhsZBXEn1HTupFVjw3HZ-FMffOSuyAkLZvUZK61D5b3murjdJZsL2Ag07guCclDOisnkoTy_DxJQ9UR7vPLa4P2e8n-tVYmbqng8"
                alt="Professional portrait of an English learner wearing a headset"
                className="h-full w-full rounded-[14px] object-cover"
            />
            <div className="pointer-events-none absolute inset-0 rounded-[14px] border border-white/10 bg-white/5" />

            <div className="absolute bottom-24 right-[-10px] flex items-center gap-3 rounded-xl border border-white/25 bg-white/90 px-3 py-2 text-[#25304d] shadow-[0_8px_22px_rgba(18,28,56,0.2)]">
                <span className="flex h-8 w-8 items-center justify-center rounded-full bg-[#f682c3] text-[#6f2465]">
                    <TrendingUp size={15} />
                </span>
                <div>
                    <p className="text-[9px] font-bold uppercase tracking-[0.14em] text-[#7a849f]">
                        Fluency Peak
                    </p>
                    <p className="text-[16px] font-semibold leading-none">+12% Confidence</p>
                </div>
            </div>

            <div className="absolute inset-0 rounded-[14px] bg-[linear-gradient(180deg,rgba(14,22,45,0)_58%,rgba(14,22,45,0.58)_100%)]" />
        </div>
    );
}
