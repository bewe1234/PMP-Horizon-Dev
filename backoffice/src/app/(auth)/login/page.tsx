import { Metadata } from "next";
import LoginForm from "@/features/auth/components/LoginForm";

export const metadata: Metadata = { title: "Login — PMP Horizon Backoffice" };

export default function LoginPage() {
  return <LoginForm />;
}
