export default function RootLayout({ children }) {
  return (
    <html lang="id">
      <head>
        <title>Ringkas Pengumuman</title>
        <meta charSet="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
      </head>
      <body style={{ fontFamily: "system-ui, sans-serif", padding: "2rem", maxWidth: "720px", margin: "0 auto" }}>
        {children}
      </body>
    </html>
  );
}