import { Metadata } from "next";
import Header from "@/components/layout/Header";
import UsersTable from "@/features/users/components/UsersTable";

export const metadata: Metadata = { title: "Pengguna — PMP Horizon" };

export default function UsersPage() {
  return (
    <>
      <Header title="Manajemen Pengguna" />
      <div className="flex-1 overflow-y-auto p-6">
        <UsersTable />
      </div>
    </>
  );
}
