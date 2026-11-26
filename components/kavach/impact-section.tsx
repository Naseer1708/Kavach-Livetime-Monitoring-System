"use client"

import { TrendingDown, Clock, Leaf, Shield } from "lucide-react"

const benefits = [
  {
    icon: TrendingDown,
    title: "Reduced Crop Loss",
    description: "Protects crops from wildlife damage, significantly reducing annual losses for farmers.",
    stat: "Up to 70%",
    statLabel: "Reduction in crop loss",
  },
  {
    icon: Clock,
    title: "Increased Farmer Productivity",
    description: "Farmers no longer need to guard fields at night, freeing up time for other activities.",
    stat: "24/7",
    statLabel: "Automated protection",
  },
  {
    icon: Leaf,
    title: "Sustainable Agriculture",
    description: "Eco-friendly crop protection solution that doesn't harm wildlife or the environment.",
    stat: "Zero",
    statLabel: "Chemical usage",
  },
  {
    icon: Shield,
    title: "Improved Farm Security",
    description: "Continuous monitoring and protection with real-time alerts and analytics.",
    stat: "Real-time",
    statLabel: "Monitoring & alerts",
  },
]

export function ImpactSection() {
  return (
    <section className="py-24 relative overflow-hidden">
      <div className="absolute inset-0 bg-gradient-to-b from-background via-secondary/20 to-background" />
      
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-3xl sm:text-4xl font-bold mb-4">
            Impact & <span className="text-primary">Benefits</span>
          </h2>
          <p className="text-muted-foreground max-w-2xl mx-auto">
            Transforming crop protection with measurable results
          </p>
        </div>

        <div className="grid md:grid-cols-2 gap-8">
          {benefits.map((benefit, index) => (
            <div 
              key={index}
              className="relative group"
            >
              <div className="absolute inset-0 bg-gradient-to-r from-primary/5 to-transparent rounded-2xl transform group-hover:from-primary/10 transition-all duration-300" />
              <div className="relative p-8 flex gap-6">
                <div className="flex-shrink-0">
                  <div className="w-16 h-16 rounded-2xl bg-primary/10 flex items-center justify-center group-hover:bg-primary/20 transition-colors">
                    <benefit.icon className="w-8 h-8 text-primary" />
                  </div>
                </div>
                <div className="flex-1">
                  <h3 className="text-xl font-semibold mb-2">{benefit.title}</h3>
                  <p className="text-muted-foreground mb-4 leading-relaxed">{benefit.description}</p>
                  <div className="flex items-baseline gap-2">
                    <span className="text-2xl font-bold text-primary">{benefit.stat}</span>
                    <span className="text-sm text-muted-foreground">{benefit.statLabel}</span>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
