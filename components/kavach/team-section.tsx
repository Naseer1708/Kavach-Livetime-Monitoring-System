"use client"

import { Card, CardContent } from "@/components/ui/card"
import { Github, Linkedin, Mail } from "lucide-react"

const team = [
  {
    name: "Sai Sumit Panigrahi",
    role: "Team Lead & AI Engineer",
    avatar: "SS",
  },
  {
    name: "MD Nasseruddin",
    role: "Hardware & Embedded Systems",
    avatar: "MN",
  },
  {
    name: "A Sai Surya Manoj",
    role: "AI Model Development",
    avatar: "SM",
  },
  {
    name: "Bharath Bhurji",
    role: "Software Development",
    avatar: "BB",
  },
]

export function TeamSection() {
  return (
    <section id="team" className="py-24 relative overflow-hidden">
      <div className="absolute inset-0 bg-gradient-to-b from-background via-secondary/20 to-background" />
      
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-3xl sm:text-4xl font-bold mb-4">
            Meet the <span className="text-primary">Team</span>
          </h2>
          <p className="text-muted-foreground max-w-2xl mx-auto">
            A passionate team of engineers and innovators working to revolutionize crop protection
          </p>
        </div>

        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {team.map((member, index) => (
            <Card 
              key={index}
              className="bg-card/50 backdrop-blur border-border/50 hover:border-primary/50 transition-all duration-300 group"
            >
              <CardContent className="p-6 text-center">
                <div className="w-20 h-20 rounded-full bg-gradient-to-br from-primary/30 to-primary/10 flex items-center justify-center mx-auto mb-4 group-hover:from-primary/40 group-hover:to-primary/20 transition-colors">
                  <span className="text-2xl font-bold text-primary">{member.avatar}</span>
                </div>
                <h3 className="font-semibold text-lg mb-1">{member.name}</h3>
                <p className="text-sm text-muted-foreground mb-4">{member.role}</p>
                <div className="flex items-center justify-center gap-3">
                  <button className="w-8 h-8 rounded-full bg-secondary/50 flex items-center justify-center hover:bg-primary/20 transition-colors">
                    <Linkedin className="w-4 h-4 text-muted-foreground hover:text-primary" />
                  </button>
                  <button className="w-8 h-8 rounded-full bg-secondary/50 flex items-center justify-center hover:bg-primary/20 transition-colors">
                    <Github className="w-4 h-4 text-muted-foreground hover:text-primary" />
                  </button>
                  <button className="w-8 h-8 rounded-full bg-secondary/50 flex items-center justify-center hover:bg-primary/20 transition-colors">
                    <Mail className="w-4 h-4 text-muted-foreground hover:text-primary" />
                  </button>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </section>
  )
}
