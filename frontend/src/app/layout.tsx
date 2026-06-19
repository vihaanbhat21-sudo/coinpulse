import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "CoinPulse — Personal Finance Dashboard",
  description:
    "Track income and expenses, visualize spending, and stay on top of your balance.",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body className="font-sans antialiased">{children}</body>
    </html>
  );
}
