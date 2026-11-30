import type { Metadata } from "next";
import { Inter, Noto_Sans_Bengali } from "next/font/google";
import "./globals.css";

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
  display: "swap",
});

const notoBengali = Noto_Sans_Bengali({
  subsets: ["bengali"],
  weight: ["400", "500", "600", "700"],
  variable: "--font-bengali",
  display: "swap",
});

export const metadata: Metadata = {
  title: "Learn With Sandwip | Bilingual Multi-Domain Learning Platform",
  description:
    "Structured bilingual (Bengali & English) courses across Computer Science, Physics, Mathematics, Nanotechnology, Aviation Science, and Languages.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={`${inter.variable} ${notoBengali.variable}`}>
      <body className="min-h-screen bg-ivory-100 font-sans text-ink antialiased">
        {children}
      </body>
    </html>
  );
}
