import React from 'react';

export const metadata = {
  title: 'CareerAI — AI Career Command Center',
  description: 'Persistent 24/7 AI Career Engine and Management Dashboard',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap" rel="stylesheet" />
      </head>
      <body style={{
        margin: 0,
        padding: 0,
        backgroundColor: '#0a0a0f',
        color: '#f1f5f9',
        fontFamily: "'Inter', sans-serif"
      }}>
        {children}
      </body>
    </html>
  );
}
