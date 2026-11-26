"use client"

import { Eye, Radio, Sun, Wifi, Leaf, Zap } from "lucide-react"

const features = [
  {
    icon: Eye,
    title: "AI Animal Detection",
    description: "Real-time detection of animals using computer vision models trained on diverse wildlife datasets.",
  },
  {
    icon: Radio,
    title: "Adaptive Ultrasonic Repelling",
    description: "Dynamic frequency signals that change patterns to prevent animals from adapting to the system.",
  },
  {
    icon: Sun,
    title: "Solar Powered Operation",
    description: "System runs entirely on solar energy, making it perfect for remote farm areas without electricity.",
  },
  {
    icon: Wifi,
    title: "IoT Monitoring",
    description: "Farmers can monitor the system remotely through a mobile app with real-time alerts and analytics.",
  },
  {
    icon: Leaf,
    title: "Eco Friendly Protection",
    description: "No chemicals and no harm to wildlife. A sustainable approach to crop protection.",
  },
  {
    icon: Zap,
    title: "Automated Operation",
    description: "Works automatically 24/7 without human intervention, providing constant farm protection.",
  },
]

export function FeaturesSection() {
  return (
    <section className="py-24 relative">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-3xl sm:text-4xl font-bold mb-4">
            Key Features of <span className="text-primary">KAVACH</span>
          </h2>
          <p className="text-muted-foreground max-w-2xl mx-auto">
            A comprehensive solution designed to address every aspect of crop protection
          </p>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
          {features.map((feature, index) => (
            <div 
              key={index}
              className="relative group"
            >
              <div className="absolute inset-0 bg-gradient-to-r from-primary/10 to-primary/5 rounded-2xl transform group-hover:scale-105 transition-transform duration-300" />
              <div className="relative p-6 space-y-4">
                <div className="w-14 h-14 rounded-xl bg-primary/10 flex items-center justify-center group-hover:bg-primary/20 transition-colors">
                  <feature.icon className="w-7 h-7 text-primary" />
                </div>
                <h3 className="text-xl font-semibold">{feature.title}</h3>
                <p className="text-muted-foreground leading-relaxed">{feature.description}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
