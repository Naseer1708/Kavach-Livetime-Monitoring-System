"use client"

import { Camera, Cpu, Radio, MoveRight, Shield, ArrowDown } from "lucide-react"

const steps = [
  {
    icon: Camera,
    title: "Camera Detects Animal",
    description: "AI-powered camera continuously monitors the field for animal movement",
  },
  {
    icon: Cpu,
    title: "AI Model Identifies",
    description: "YOLO-based computer vision identifies the type of animal detected",
  },
  {
    icon: Radio,
    title: "Ultrasonic Signal Triggered",
    description: "System activates appropriate ultrasonic frequency for the detected animal",
  },
  {
    icon: MoveRight,
    title: "Animals Move Away",
    description: "Ultrasonic waves safely repel animals without causing them harm",
  },
  {
    icon: Shield,
    title: "Farm Protected",
    description: "Crops remain safe with continuous 24/7 automated protection",
  },
]

export function WorkflowSection() {
  return (
    <section className="py-24 relative overflow-hidden">
      <div className="absolute inset-0 bg-gradient-to-b from-background via-secondary/20 to-background" />
      
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-3xl sm:text-4xl font-bold mb-4">
            System <span className="text-primary">Workflow</span>
          </h2>
          <p className="text-muted-foreground max-w-2xl mx-auto">
            A seamless automated process from detection to protection
          </p>
        </div>

        {/* Desktop Workflow */}
        <div className="hidden lg:flex items-center justify-between gap-4">
          {steps.map((step, index) => (
            <div key={index} className="flex items-center">
              <div className="flex flex-col items-center text-center">
                <div className="relative">
                  <div className="w-20 h-20 rounded-2xl bg-card border border-border flex items-center justify-center shadow-lg group hover:border-primary/50 transition-all duration-300">
                    <step.icon className="w-8 h-8 text-primary" />
                  </div>
                  <div className="absolute -top-2 -right-2 w-6 h-6 rounded-full bg-primary text-primary-foreground text-xs font-bold flex items-center justify-center">
                    {index + 1}
                  </div>
                </div>
                <h3 className="mt-4 font-semibold text-sm">{step.title}</h3>
                <p className="mt-2 text-xs text-muted-foreground max-w-[140px]">{step.description}</p>
              </div>
              {index < steps.length - 1 && (
                <div className="flex-shrink-0 mx-4">
                  <div className="w-12 h-0.5 bg-gradient-to-r from-primary/50 to-primary/20" />
                </div>
              )}
            </div>
          ))}
        </div>

        {/* Mobile Workflow */}
        <div className="lg:hidden space-y-6">
          {steps.map((step, index) => (
            <div key={index}>
              <div className="flex items-start gap-4">
                <div className="relative flex-shrink-0">
                  <div className="w-14 h-14 rounded-xl bg-card border border-border flex items-center justify-center shadow-lg">
                    <step.icon className="w-6 h-6 text-primary" />
                  </div>
                  <div className="absolute -top-2 -right-2 w-5 h-5 rounded-full bg-primary text-primary-foreground text-xs font-bold flex items-center justify-center">
                    {index + 1}
                  </div>
                </div>
                <div>
                  <h3 className="font-semibold">{step.title}</h3>
                  <p className="text-sm text-muted-foreground mt-1">{step.description}</p>
                </div>
              </div>
              {index < steps.length - 1 && (
                <div className="ml-7 my-4">
                  <ArrowDown className="w-4 h-4 text-primary/50" />
                </div>
              )}
            </div>
          ))}
        </div>

        {/* Animated Diagram */}
        <div className="mt-16 relative">
          <div className="aspect-video max-w-3xl mx-auto rounded-2xl bg-card/50 border border-border/50 overflow-hidden relative">
            <div className="absolute inset-0 flex items-center justify-center">
              {/* Farm Background */}
              <div className="absolute inset-0 opacity-20">
                <div className="absolute bottom-0 left-0 right-0 h-1/3 bg-gradient-to-t from-primary/30 to-transparent" />
              </div>
              
              {/* Central Device */}
              <div className="relative">
                <div className="w-24 h-24 rounded-2xl bg-card border border-primary/30 flex items-center justify-center shadow-xl">
                  <Shield className="w-12 h-12 text-primary" />
                </div>
                
                {/* Scanning Effect */}
                <div className="absolute inset-0 overflow-hidden rounded-2xl">
                  <div className="absolute inset-0 bg-gradient-to-b from-primary/20 to-transparent animate-scan-line" />
                </div>
                
                {/* Ultrasonic Waves */}
                <div className="absolute inset-0 flex items-center justify-center">
                  <div className="w-24 h-24 rounded-full border border-primary/30 animate-wave-expand" />
                  <div className="absolute w-24 h-24 rounded-full border border-primary/20 animate-wave-expand" style={{ animationDelay: "1s" }} />
                  <div className="absolute w-24 h-24 rounded-full border border-primary/10 animate-wave-expand" style={{ animationDelay: "2s" }} />
                </div>
              </div>
            </div>
            
            {/* Status Indicators */}
            <div className="absolute top-4 left-4 flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-primary animate-pulse" />
              <span className="text-xs text-muted-foreground">System Active</span>
            </div>
            <div className="absolute top-4 right-4 flex items-center gap-2">
              <Camera className="w-4 h-4 text-primary" />
              <span className="text-xs text-muted-foreground">AI Monitoring</span>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
