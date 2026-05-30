import { Metadata } from "next";
import Header from "@/components/layout/Header";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import DivisionsTab from "@/features/organisasi/components/DivisionsTab";
import PositionsTab from "@/features/organisasi/components/PositionsTab";

export const metadata: Metadata = { title: "Organisasi — PMP Horizon" };

export default function OrganisasiPage() {
  return (
    <>
      <Header title="Organisasi" />
      <div className="flex-1 overflow-y-auto p-6">
        <Tabs defaultValue="divisions">
          <TabsList className="mb-4">
            <TabsTrigger value="divisions" className="text-xs">Divisi / Unit</TabsTrigger>
            <TabsTrigger value="positions" className="text-xs">Jabatan</TabsTrigger>
          </TabsList>
          <TabsContent value="divisions">
            <DivisionsTab />
          </TabsContent>
          <TabsContent value="positions">
            <PositionsTab />
          </TabsContent>
        </Tabs>
      </div>
    </>
  );
}
