"use client";

import { cn } from "@/lib/utils";

function SpinnerBase({ className }) {
  return (
    <span
      className={cn(
        "inline-block animate-spin rounded-full border-2 border-primary/20 border-t-primary",
        className
      )}
      aria-hidden="true"
    />
  );
}

export function PageLoader() {
  return (
    <div className="flex min-h-screen items-center justify-center bg-surface">
      <SpinnerBase className="h-12 w-12" />
    </div>
  );
}

export function SectionLoader({ className }) {
  return (
    <div className={cn("flex w-full items-center justify-center py-10", className)}>
      <SpinnerBase className="h-8 w-8" />
    </div>
  );
}

export function InlineLoader({ className }) {
  return <SpinnerBase className={cn("h-4 w-4 align-middle", className)} />;
}

export function ButtonLoader({ className }) {
  return <SpinnerBase className={cn("h-3.5 w-3.5 border-white/30 border-t-white", className)} />;
}

export function AnalyzingLoader() {
  return (
    <div className="flex w-full flex-col items-center justify-center gap-5 rounded-2xl bg-[#1a1f2b] px-6 py-10 text-center text-white">
      <div className="flex items-end gap-2" aria-label="Analyzing audio">
        <span className="h-6 w-2 animate-[pulse_1s_ease-in-out_infinite] rounded-full bg-[#4a40e0]" />
        <span className="h-10 w-2 animate-[pulse_1s_ease-in-out_.15s_infinite] rounded-full bg-[#6158eb]" />
        <span className="h-14 w-2 animate-[pulse_1s_ease-in-out_.3s_infinite] rounded-full bg-[#7c74f4]" />
        <span className="h-10 w-2 animate-[pulse_1s_ease-in-out_.45s_infinite] rounded-full bg-[#6158eb]" />
        <span className="h-6 w-2 animate-[pulse_1s_ease-in-out_.6s_infinite] rounded-full bg-[#4a40e0]" />
      </div>
      <p className="text-sm font-medium text-[#e1e5ff]">Analyzing your speech...</p>
    </div>
  );
}

export function SkeletonCard({ className }) {
  return (
    <div
      className={cn(
        "h-28 w-full animate-pulse rounded-2xl border border-[#e8eaf8] bg-surface",
        className
      )}
      aria-hidden="true"
    />
  );
}

export function SkeletonText({ lines = 3, className }) {
  return (
    <div className={cn("space-y-2", className)} aria-hidden="true">
      {Array.from({ length: lines }).map((_, index) => (
        <div
          key={index}
          className={cn(
            "h-3 animate-pulse rounded bg-[#e8eaf8]",
            index === lines - 1 ? "w-2/3" : "w-full"
          )}
        />
      ))}
    </div>
  );
}
