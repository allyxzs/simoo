import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "reactflow/dist/style.css";
import "./globals.css";

const inter = Inter({ subsets: ["latin"], variable: "--font" });

export const metadata: Metadata = { title: "SIMOO — Simulation Studio", description: "Simulate. Predict. Decide." };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="pt-BR" className={inter.variable}>
      <body>{children}</body>
    </html>
  );
}
