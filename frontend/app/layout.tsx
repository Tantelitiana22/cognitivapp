import './globals.css';

export const metadata = {
  title: 'Cognitiva',
  description: 'LangGraph + MCP publishing studio'
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
