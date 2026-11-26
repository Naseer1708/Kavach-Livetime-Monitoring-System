"use client"

import { Lightbulb, TestTube, Rocket, Globe } from "lucide-react"

const phases = [
  {
    icon: Lightbulb,
    phase: "Phase 1",
    title: "Prototype Development",
    description: "Design and build the initial KAVACH prototype with core AI detection and ultrasonic repelling capabilities.",
    status: "completed",
    timeline: "Q1 2025",
  },
  {
    icon: TestTube,
    phase: "Phase 2",
    title: "Pilot Farm Testing",
    description: "Deploy prototypes in selected farms for real-world testing, gather feedback, and iterate on design.",
    status: "current",
    timeline: "Q2-Q3 2025",
  },
  {
    icon: Rocket,
    phase: "Phase 3",
    title: "Large Scale Deployment",
    description: "Partner with agricultural organizations for wider deployment across multiple regions in India.",
    status: "upcoming",
    timeline: "Q4 2025 - Q2 2026",
  },
  {
    icon: Globe,
    phase: "Phase 4",
    title: "AI Agriculture Ecosystem",
    description: "Expand to a comprehensive smart farming platform with multiple AI-powered agricultural solutions.",
    status: "upcoming",
    timeline: "2027 onwards",
  },
]

export function RoadmapSection() {
  return (
    <section className="py-24 relative">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-3xl sm:text-4xl font-bold mb-4">
            Future <span className="text-primary">Roadmap</span>
          </h2>
          <p className="text-muted-foreground max-w-2xl mx-auto">
            Our journey from prototype to a comprehensive agricultural technology platform
          </p>
        </div>

        <div className="relative">
          {/* Timeline Line */}
          <div className="absolute left-8 top-0 bottom-0 w-0.5 bg-gradient-to-b from-primary via-primary/50 to-primary/20 hidden md:block" />

          <div className="space-y-12">
            {phases.map((phase, index) => (
              <div key={index} className="relative flex gap-8">
                {/* Timeline Node */}
                <div className="hidden md:flex flex-col items-center">
                  <div className={`w-16 h-16 rounded-2xl flex items-center justify-center border-2 ${
                    phase.status === "completed" 
                      ? "bg-primary border-primary" 
                      : phase.status === "current"
                      ? "bg-primary/20 border-primary"
                      : "bg-card border-border"
                  }`}>
                    <phase.icon className={`w-8 h-8 ${
                      phase.status === "completed" 
                        ? "text-primary-foreground" 
                        : "text-primary"
                    }`} />
                  </div>
                </div>

                {/* Content */}
                <div className={`flex-1 p-6 rounded-2xl border ${
                  phase.status === "current" 
                    ? "bg-primary/10 border-primary/30" 
                    : "bg-card/50 border-border/50"
                }`}>
                  <div className="flex flex-wrap items-center gap-3 mb-3">
                    <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                      phase.status === "completed" 
                        ? "bg-primary/20 text-primary" 
                        : phase.status === "current"
                        ? "bg-primary text-primary-foreground"
                        : "bg-muted text-muted-foreground"
                    }`}>
                      {phase.phase}
                    </span>
                    <span className="text-xs text-muted-foreground">{phase.timeline}</span>
                    {phase.status === "current" && (
                      <span className="flex items-center gap-1 text-xs text-primary">
                        <span className="w-2 h-2 rounded-full bg-primary animate-pulse" />
                        In Progress
                      </span>
                    )}
                  </div>
                  <h3 className="text-xl font-semibold mb-2">{phase.title}</h3>
                  <p className="text-muted-foreground leading-relaxed">{phase.description}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  )
}
