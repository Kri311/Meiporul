import "./globals.css";

export const metadata = {
  title: "Meiporul: Eye of Truth",
  description: "Follow English and Tamil news coverage across event timelines with Meiporul, Eye of Truth.",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <head>
        {/* The app has its own light/dark themes; prevent Dark Reader from
            recoloring the page and mutating markup before React hydrates. */}
        <meta name="darkreader-lock" />
      </head>
      <body>{children}</body>
    </html>
  );
}
