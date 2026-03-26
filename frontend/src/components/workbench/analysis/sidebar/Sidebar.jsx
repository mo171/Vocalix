"use client";

import OverallPerformance from "./OverallPerformance";
import PersonlisedInsights from "./PersonlisedInsights";

export default function Sidebar() {
  return (
    <aside className="w-[320px] flex flex-col shrink-0">
      <OverallPerformance />
      <PersonlisedInsights />
    </aside>
  );
}
