import type { Metadata, Viewport } from 'next'
import { Inter, Space_Grotesk } from 'next/font/google'
import { Analytics } from '@vercel/analytics/next'
import './globals.css'

const inter = Inter({ 
  subsets: ["latin"],
  variable: '--font-inter'
});

const spaceGrotesk = Space_Grotesk({ 
  subsets: ["latin"],
  variable: '--font-space-grotesk'
});

export const metadata: Metadata = {
  title: 'KAVACH - AI Driven Ultrasonic Animal Repelling System',
  description: 'KAVACH is an AI-driven ultrasonic animal repelling system that detects animals using computer vision and repels them using adaptive ultrasonic frequencies, protecting crops without harming wildlife.',
  keywords: ['agriculture', 'AI', 'crop protection', 'ultrasonic', 'animal repelling', 'smart farming', 'IoT', 'computer vision', 'wildlife protection', 'sustainable farming'],
  authors: [{ name: 'KAVACH Team' }],
  metadataBase: new URL('https://kavach.vercel.app'),
  openGraph: {
    title: 'KAVACH - AI Driven Ultrasonic Animal Repelling System',
    description: 'Protect your crops with AI-powered computer vision and adaptive ultrasonic technology. KAVACH detects animals and safely repels them without harm.',
    type: 'website',
    locale: 'en_US',
    siteName: 'KAVACH',
  },
  twitter: {
    card: 'summary_large_image',
    title: 'KAVACH - AI Driven Crop Protection',
    description: 'AI-powered ultrasonic animal repelling system for sustainable agriculture.',
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      'max-video-preview': -1,
      'max-image-preview': 'large',
      'max-snippet': -1,
    },
  },
  icons: {
    icon: [
      {
        url: '/icon-light-32x32.png',
        media: '(prefers-color-scheme: light)',
      },
      {
        url: '/icon-dark-32x32.png',
        media: '(prefers-color-scheme: dark)',
      },
      {
        url: '/icon.svg',
        type: 'image/svg+xml',
      },
    ],
    apple: '/apple-icon.png',
  },
}

export const viewport: Viewport = {
  themeColor: '#1a2f23',
  width: 'device-width',
  initialScale: 1,
}

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode
}>) {
  return (
    <html lang="en" className="dark">
      <body className={`${inter.variable} ${spaceGrotesk.variable} font-sans antialiased`}>
        {children}
        <Analytics />
      </body>
    </html>
  )
}
