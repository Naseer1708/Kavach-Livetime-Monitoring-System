"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Brain, Radio, Wifi, RefreshCw, Leaf } from "lucide-react"

const features = [
  {
    icon: Brain,
    title: "AI-Based Animal Detection",
    description: "Computer vision models detect animals in real time with high accuracy using advanced YOLO models.",
  },
  {
    icon: Radio,
    title: "Ultrasonic Frequency Signals",
    description: "Animals are safely repelled using ultrasonic sound waves that are inaudible to humans.",
  },
  {
    icon: Wifi,
    title: "IoT Connectivity",
    description: "Remote monitoring and alerts through IoT systems enable farmers to track activity from anywhere.",
  },
  {
    icon: RefreshCw,
    title: "Adaptive Frequency Technology",
    description: "Frequencies continuously change to prevent animals from adapting to the repelling signals.",
  },
  {
    icon: Leaf,
    title: "Eco Friendly System",
    description: "No chemicals, no harm to animals or environment. Sustainable crop protection solution.",
  },
]

export function SolutionSection() {
  return (
    <section id="solution" className="py-24 relative">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-3xl sm:text-4xl font-bold mb-4">
            Introducing <span className="text-primary">KAVACH</span>
          </h2>
          <p className="text-muted-foreground max-w-3xl mx-auto leading-relaxed">
            KAVACH combines AI detection, ultrasonic repelling technology and IoT monitoring 
            to create a fully automated crop protection system that works 24/7 without human intervention.
          </p>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map((feature, index) => (
            <Card 
              key={index}
              className="bg-card/50 backdrop-blur border-border/50 hover:border-primary/50 transition-all duration-300 group relative overflow-hidden"
            >
              <div className="absolute top-0 right-0 w-32 h-32 bg-primary/5 rounded-full -translate-y-1/2 translate-x-1/2 group-hover:bg-primary/10 transition-colors" />
              <CardHeader className="relative">
                <div className="w-12 h-12 rounded-lg bg-primary/10 flex items-center justify-center mb-4 group-hover:bg-primary/20 transition-colors">
                  <feature.icon className="w-6 h-6 text-primary" />
                </div>
                <CardTitle className="text-lg">{feature.title}</CardTitle>
              </CardHeader>
              <CardContent className="relative">
                <p className="text-sm text-muted-foreground leading-relaxed">{feature.description}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </section>
  )
}
