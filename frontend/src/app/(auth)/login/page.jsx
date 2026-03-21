"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useForm } from "react-hook-form";
import { useRouter } from "next/navigation";
import { useAuth, useAuthActions, useAuthStore } from "@/store/authStore";
import { AlertCircle } from "lucide-react";
import { apiPost } from "@/lib/api";
import { ButtonLoader } from "@/components/shared/Loaders";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  CardDescription,
} from "@/components/ui/card";

export default function LoginPage() {
  const router = useRouter();
  const { signIn } = useAuthActions();
  const { isAuthenticated, loading, authError } = useAuth();
  const [genericError, setGenericError] = useState("");

  useEffect(() => {
    if (!loading && isAuthenticated) {
      router.replace("/dashboard");
    }
  }, [isAuthenticated, loading, router]);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm();

  const onSubmit = async (data) => {
    setGenericError("");
    try {
      await signIn(data.email, data.password);
      const authUser = useAuthStore.getState().user;
      if (!authUser?.id || !authUser?.email) {
        throw new Error("Unable to load authenticated user");
      }

      const syncResponse = await apiPost("/auth/sync", {
        user_id: authUser.id,
        email: authUser.email,
      });

      if (syncResponse?.onboarding_completed) {
        router.push("/dashboard");
      } else {
        router.push("/onboarding");
      }
    } catch (error) {
      setGenericError(error.message || "Invalid email or password");
    }
  };

  if (loading || isAuthenticated) {
    return null;
  }

  return (
    <Card className="rounded-[28px] border border-[#d8dcec] bg-[#f7f8fc] shadow-[0_20px_50px_rgba(41,52,84,0.08)]">
      <CardHeader className="space-y-1 pb-4 text-left sm:px-8 sm:pt-8">
        <CardTitle className="text-[38px] font-bold tracking-[-0.02em] text-[#2b344d]">
          Welcome Back
        </CardTitle>
        <CardDescription className="text-[15px] text-[#8189a3]">
          Continue your journey to fluent English
        </CardDescription>
      </CardHeader>
      <CardContent className="grid gap-5 sm:px-8 sm:pb-8">
        <form onSubmit={handleSubmit(onSubmit)} className="grid gap-5">
          <div className="grid gap-2.5">
            <Label htmlFor="email" className="text-sm font-semibold text-[#616a84]">
              Email Address
            </Label>
            <Input
              id="email"
              placeholder="name@company.com"
              type="email"
              autoCapitalize="none"
              autoComplete="email"
              autoCorrect="off"
              disabled={isSubmitting}
              className="h-12 rounded-xl border border-[#e6e9f5] bg-[#eceff8] text-[#2b344d] placeholder:text-[#9ca3bb]"
              {...register("email", {
                required: "Email is required",
                pattern: {
                  value: /^[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}$/i,
                  message: "Invalid email address",
                },
              })}
            />
            {errors.email && (
              <p className="text-xs text-red-400">{errors.email.message}</p>
            )}
          </div>

          <div className="grid gap-2.5">
            <div className="flex items-center justify-between">
              <Label
                htmlFor="password"
                className="text-sm font-semibold text-[#616a84]"
              >
                Password
              </Label>
              <Link
                href="/auth/reset-password"
                className="text-xs font-semibold text-[#4f49e6] hover:text-[#655fec]"
              >
                Forgot password?
              </Link>
            </div>
            <Input
              id="password"
              placeholder="••••••••"
              type="password"
              disabled={isSubmitting}
              className="h-12 rounded-xl border border-[#e6e9f5] bg-[#eceff8] text-[#2b344d] placeholder:text-[#9ca3bb]"
              {...register("password", { required: "Password is required" })}
            />
            {errors.password && (
              <p className="text-xs text-red-400">{errors.password.message}</p>
            )}
          </div>

          {(authError?.login || genericError) && (
            <div className="flex items-center gap-2 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-600">
              <AlertCircle className="h-4 w-4" />
              {authError?.login || genericError}
            </div>
          )}

          <Button
            type="submit"
            disabled={isSubmitting}
            className="h-12 w-full rounded-xl bg-[#4f49e6] text-base font-semibold text-white shadow-[0_10px_22px_rgba(79,73,230,0.35)] hover:bg-[#4640db]"
          >
            {isSubmitting ? (
              <>
                <ButtonLoader className="mr-2" />
                Signing In...
              </>
            ) : (
              "Login"
            )}
          </Button>
        </form>

        <div className="text-center text-sm text-[#7f88a3]">
          Don't have an account?{" "}
          <Link href="/signup" className="font-semibold text-[#4f49e6] hover:text-[#655fec]">
            Sign up
          </Link>
        </div>

        <div className="text-center text-[11px] text-[#9aa1b8]">
          <div className="inline-flex items-center gap-4">
            <span>Privacy Policy</span>
            <span>Terms of Service</span>
            <span>Support</span>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
