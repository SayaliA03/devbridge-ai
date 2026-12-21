import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { Sidebar } from "@/components/Sidebar";

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
});

export const metadata: Metadata = {
  title: "DevBridge AI — Cross-Lingual Engineering Intelligence",
  description:
    "English-first AI & Data Science platform for Japan–Global IT teams: JP→EN Keigo nuance extraction, Spec-to-PR verification, semantic search, and ML sprint delay prediction.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className={inter.variable}>
      <body className="font-sans">
        <div className="flex min-h-screen bg-slate-50">
          <Sidebar />
          <main className="min-w-0 flex-1 px-4 pb-12 pt-16 sm:px-8 lg:pt-8">
            <div className="mx-auto max-w-7xl">{children}</div>
          </main>
        </div>
      </body>
    </html>
  );
}
