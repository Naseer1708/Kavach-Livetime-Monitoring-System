"use client"

import Image from "next/image"
import { Card, CardContent } from "@/components/ui/card"
import { Sun, Camera, Radio, Wifi, Battery, Shield } from "lucide-react"

const components = [
  {
    icon: Sun,
    title: "Solar Panel",
    description: "Sustainable power source for remote farm deployment",
  },
  {
    icon: Camera,
    title: "AI Camera Module",
    description: "High-resolution camera with night vision capability",
  },
  {
    icon: Radio,
    title: "Ultrasonic Emitters",
    description: "Multi-directional speakers for wide area coverage",
  },
  {
    icon: Wifi,
    title: "IoT Communication Module",
    description: "LoRa/WiFi connectivity for remote monitoring",
  },
  {
    icon: Battery,
    title: "Battery System",
    description: "Long-lasting battery for 24/7 operation",
  },
  {
    icon: Shield,
    title: "Weatherproof Casing",
    description: "Durable enclosure for all weather conditions",
  },
]

export function ProductSection() {
  return (
    <section className="py-24 relative">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-3xl sm:text-4xl font-bold mb-4">
            Product <span className="text-primary">Design</span>
          </h2>
          <p className="text-muted-foreground max-w-2xl mx-auto">
            Our prototype combines cutting-edge technology with robust design for reliable field deployment
          </p>
        </div>

        <div className="grid lg:grid-cols-2 gap-12 items-center">
          {/* Product Image */}
          <div className="relative order-2 lg:order-1">
            <div className="relative aspect-square max-w-md mx-auto">
              <div className="absolute inset-0 bg-gradient-to-br from-primary/20 to-transparent rounded-3xl" />
              <Image
                src="https://hebbkx1anhila5yf.public.blob.vercel-storage.com/Screenshot%202026-01-21%20074437-U2DYAOiQs43w1L2QsRyRJu3y6LHxjJ.png"
                alt="KAVACH Product Prototype - AI-powered ultrasonic animal repelling device with solar panel"
                fill
                className="object-contain rounded-3xl"
              />
              
              {/* Highlight Points */}
              <div className="absolute top-[15%] right-[20%] w-3 h-3 rounded-full bg-primary animate-pulse">
                <div className="absolute inset-0 rounded-full bg-primary/50 animate-ping" />
              </div>
              <div className="absolute top-[50%] left-[20%] w-3 h-3 rounded-full bg-primary animate-pulse" style={{ animationDelay: "0.5s" }}>
                <div className="absolute inset-0 rounded-full bg-primary/50 animate-ping" style={{ animationDelay: "0.5s" }} />
              </div>
              <div className="absolute bottom-[25%] right-[15%] w-3 h-3 rounded-full bg-primary animate-pulse" style={{ animationDelay: "1s" }}>
                <div className="absolute inset-0 rounded-full bg-primary/50 animate-ping" style={{ animationDelay: "1s" }} />
              </div>
            </div>
          </div>

          {/* Components List */}
          <div className="order-1 lg:order-2 grid sm:grid-cols-2 gap-4">
            {components.map((component, index) => (
              <Card 
                key={index}
                className="bg-card/50 backdrop-blur border-border/50 hover:border-primary/50 transition-all duration-300"
              >
                <CardContent className="p-4 flex items-start gap-3">
                  <div className="w-10 h-10 rounded-lg bg-primary/10 flex items-center justify-center flex-shrink-0">
                    <component.icon className="w-5 h-5 text-primary" />
                  </div>
                  <div>
                    <h3 className="font-semibold text-sm">{component.title}</h3>
                    <p className="text-xs text-muted-foreground mt-1">{component.description}</p>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </div>
    </section>
  )
}
