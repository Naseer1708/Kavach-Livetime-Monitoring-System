"use client"

import Link from "next/link"
import { Shield, Github, Linkedin, Mail } from "lucide-react"

export function Footer() {
  return (
    <footer className="border-t border-border/50 bg-card/30">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid md:grid-cols-4 gap-8">
          {/* Brand */}
          <div className="md:col-span-2">
            <Link href="/" className="flex items-center gap-2 mb-4">
              <Shield className="h-8 w-8 text-primary" />
              <span className="text-xl font-bold">KAVACH</span>
            </Link>
            <p className="text-sm text-muted-foreground max-w-md leading-relaxed">
              AI-driven ultrasonic animal repelling system that protects crops without harming wildlife. 
              A sustainable solution for modern agriculture.
            </p>
          </div>

          {/* Quick Links */}
          <div>
            <h3 className="font-semibold mb-4">Quick Links</h3>
            <ul className="space-y-2">
              {[
                { href: "#solution", label: "Solution" },
                { href: "#technology", label: "Technology" },
                { href: "#validation", label: "Field Validation" },
                { href: "#business", label: "Business Model" },
                { href: "#team", label: "Team" },
              ].map((link) => (
                <li key={link.href}>
                  <Link 
                    href={link.href}
                    className="text-sm text-muted-foreground hover:text-primary transition-colors"
                  >
                    {link.label}
                  </Link>
                </li>
              ))}
            </ul>
          </div>

          {/* Connect */}
          <div>
            <h3 className="font-semibold mb-4">Connect</h3>
            <div className="flex gap-3">
              <Link 
                href="https://github.com/kavach-project" 
                target="_blank"
                className="w-10 h-10 rounded-full bg-secondary/50 flex items-center justify-center hover:bg-primary/20 transition-colors"
              >
                <Github className="w-5 h-5 text-muted-foreground hover:text-primary" />
              </Link>
              <Link 
                href="https://linkedin.com/company/kavach" 
                target="_blank"
                className="w-10 h-10 rounded-full bg-secondary/50 flex items-center justify-center hover:bg-primary/20 transition-colors"
              >
                <Linkedin className="w-5 h-5 text-muted-foreground hover:text-primary" />
              </Link>
              <Link 
                href="mailto:contact@kavach.tech"
                className="w-10 h-10 rounded-full bg-secondary/50 flex items-center justify-center hover:bg-primary/20 transition-colors"
              >
                <Mail className="w-5 h-5 text-muted-foreground hover:text-primary" />
              </Link>
            </div>
          </div>
        </div>

        <div className="mt-12 pt-8 border-t border-border/50 flex flex-col sm:flex-row items-center justify-between gap-4">
          <p className="text-sm text-muted-foreground">
            © {new Date().getFullYear()} KAVACH. All rights reserved.
          </p>
          <p className="text-sm text-muted-foreground">
            Built with passion for sustainable agriculture
          </p>
        </div>
      </div>
    </footer>
  )
}
