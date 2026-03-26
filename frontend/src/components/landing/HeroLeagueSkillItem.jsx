import { memo } from 'react'

const iconBg = {
  speaking: 'bg-[#d8dcf3]',
  listening: 'bg-[#ece1df]',
  pronunciation: 'bg-[#dbdcf2]',
  grammar: 'bg-[#f2e5d9]',
}

function HeroLeagueSkillItem({ icon, label, level, progress, tone }) {
  return (
    <div className="rounded-[16px] border border-[#d9deef] bg-[#e8ecf7] px-3 py-2.5">
      <div className="mb-1 flex items-center gap-2.5">
        <div className={`flex h-8 w-8 items-center justify-center rounded-[10px] text-[16px] ${iconBg[tone]}`}>
          {icon}
        </div>
        <div className="flex-1">
          <p className="text-[14px] font-extrabold leading-none text-[#3b4460]">{label}</p>
          <p className="mt-1 text-[12px] font-bold leading-none text-[#6b7593]">{level}</p>
        </div>
      </div>
      <div className="h-1.5 rounded-full bg-[#d4dcf3]">
        <div className="h-full rounded-full bg-[#7a84f2]" style={{ width: progress }} />
      </div>
    </div>
  )
}

export default memo(HeroLeagueSkillItem)
