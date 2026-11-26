"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Users, Heart, Route, Handshake, DollarSign, Wrench, Box, Building, Receipt } from "lucide-react"

const canvasItems = [
  {
    icon: Users,
    title: "Customer Segments",
    items: ["Farmers near forest borders", "Agricultural cooperatives", "Government farms"],
    color: "text-blue-400",
  },
  {
    icon: Heart,
    title: "Value Proposition",
    items: ["Automated crop protection", "No harm to wildlife", "24/7 monitoring", "Cost-effective solution"],
    color: "text-red-400",
  },
  {
    icon: Route,
    title: "Channels",
    items: ["Agri-tech distributors", "Government programs", "Direct farmer sales", "Online platforms"],
    color: "text-yellow-400",
  },
  {
    icon: Handshake,
    title: "Customer Relationships",
    items: ["Installation support", "Mobile monitoring app", "Training sessions", "24/7 helpline"],
    color: "text-green-400",
  },
  {
    icon: DollarSign,
    title: "Revenue Streams",
    items: ["Device sales", "Maintenance services", "Software subscription", "Data analytics"],
    color: "text-primary",
  },
  {
    icon: Wrench,
    title: "Key Activities",
    items: ["Hardware manufacturing", "AI model development", "Field testing", "Customer support"],
    color: "text-orange-400",
  },
  {
    icon: Box,
    title: "Key Resources",
    items: ["AI technology", "Ultrasonic hardware", "IoT systems", "Engineering team"],
    color: "text-cyan-400",
  },
  {
    icon: Building,
    title: "Key Partners",
    items: ["Agriculture departments", "NGOs", "Farm tech distributors", "Research institutions"],
    color: "text-pink-400",
  },
  {
    icon: Receipt,
    title: "Cost Structure",
    items: ["Hardware manufacturing", "R&D expenses", "Deployment & support", "Marketing"],
    color: "text-purple-400",
  },
]

export function BusinessSection() {
  return (
    <section id="business" className="py-24 relative">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-3xl sm:text-4xl font-bold mb-4">
            Business Model <span className="text-primary">Canvas</span>
          </h2>
          <p className="text-muted-foreground max-w-2xl mx-auto">
            A comprehensive business model designed for sustainable growth and farmer empowerment
          </p>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {canvasItems.map((item, index) => (
            <Card 
              key={index}
              className="bg-card/50 backdrop-blur border-border/50 hover:border-primary/30 transition-all duration-300"
            >
              <CardHeader className="pb-2">
                <div className="flex items-center gap-3">
                  <div className={`w-10 h-10 rounded-lg bg-secondary/50 flex items-center justify-center`}>
                    <item.icon className={`w-5 h-5 ${item.color}`} />
                  </div>
                  <CardTitle className="text-base">{item.title}</CardTitle>
                </div>
              </CardHeader>
              <CardContent>
                <ul className="space-y-2">
                  {item.items.map((listItem, idx) => (
                    <li key={idx} className="text-sm text-muted-foreground flex items-start gap-2">
                      <span className={`w-1.5 h-1.5 rounded-full ${item.color.replace("text-", "bg-")} mt-1.5 flex-shrink-0`} />
                      {listItem}
                    </li>
                  ))}
                </ul>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </section>
  )
}
