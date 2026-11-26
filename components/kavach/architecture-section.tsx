"use client"

import { useState } from "react"
import Image from "next/image"
import { motion, AnimatePresence } from "framer-motion"
import { Camera, Cpu, Radio, Sun, Wifi, X } from "lucide-react"

const hotspots = [
  {
    id: "camera",
    icon: Camera,
    title: "Camera Vision Module",
    description: "Detects animals entering farmland using computer vision with high-resolution imaging and night vision capability.",
    position: { top: "18%", left: "25%" },
  },
  {
    id: "ai",
    icon: Cpu,
    title: "AI Processing Unit",
    description: "Classifies animals using deep learning models running on edge computing hardware for real-time detection.",
    position: { top: "45%", left: "15%" },
  },
  {
    id: "ultrasonic",
    icon: Radio,
    title: "Ultrasonic Repeller",
    description: "Emits adaptive ultrasonic frequencies to repel animals safely without causing harm to wildlife or humans.",
    position: { top: "70%", left: "22%" },
  },
  {
    id: "solar",
    icon: Sun,
    title: "Solar Power System",
    description: "Powers the device sustainably using solar energy for continuous 24/7 operation in remote farm locations.",
    position: { top: "22%", right: "18%" },
  },
  {
    id: "iot",
    icon: Wifi,
    title: "IoT Communication Module",
    description: "Sends real-time alerts and monitoring data to the farmer's mobile dashboard via LoRa/WiFi connectivity.",
    position: { top: "55%", right: "15%" },
  },
]

export function ArchitectureSection() {
  const [activeHotspot, setActiveHotspot] = useState<string | null>(null)

  return (
    <section id="architecture" className="py-24 relative overflow-hidden">
      <div className="absolute inset-0 bg-gradient-to-b from-background via-secondary/10 to-background" />
      
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <motion.div 
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <h2 className="text-3xl sm:text-4xl lg:text-5xl font-bold mb-4">
            System <span className="text-primary">Architecture</span>
          </h2>
          <p className="text-muted-foreground max-w-2xl mx-auto text-lg">
            Explore the components that power the KAVACH intelligent crop protection system
          </p>
        </motion.div>

        <motion.div 
          initial={{ opacity: 0, scale: 0.95 }}
          whileInView={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.8 }}
          viewport={{ once: true }}
          className="relative max-w-5xl mx-auto"
        >
          {/* Main Architecture Image */}
          <div className="relative aspect-[16/10] rounded-2xl overflow-hidden border border-border/50 bg-card/30 backdrop-blur">
            <Image
              src="https://hebbkx1anhila5yf.public.blob.vercel-storage.com/image-Mv95cw45ynZgvrE25y7usowV5AnqUi.png"
              alt="KAVACH System Architecture - AI Powered Smart Crop Protection System"
              fill
              className="object-contain"
              priority
            />
            
            {/* Interactive Hotspots */}
            {hotspots.map((hotspot) => (
              <motion.button
                key={hotspot.id}
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                transition={{ delay: 0.5, type: "spring" }}
                onClick={() => setActiveHotspot(activeHotspot === hotspot.id ? null : hotspot.id)}
                style={{
                  position: "absolute",
                  top: hotspot.position.top,
                  left: hotspot.position.left,
                  right: hotspot.position.right,
                }}
                className={`w-10 h-10 rounded-full flex items-center justify-center transition-all duration-300 z-10 ${
                  activeHotspot === hotspot.id
                    ? "bg-primary text-primary-foreground scale-125"
                    : "bg-primary/20 text-primary hover:bg-primary/40"
                }`}
              >
                <hotspot.icon className="w-5 h-5" />
                {activeHotspot !== hotspot.id && (
                  <span className="absolute inset-0 rounded-full border-2 border-primary/50 animate-ping" />
                )}
              </motion.button>
            ))}
          </div>

          {/* Tooltip Panel */}
          <AnimatePresence>
            {activeHotspot && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: 20 }}
                className="absolute bottom-4 left-4 right-4 md:bottom-8 md:left-8 md:right-8"
              >
                {hotspots
                  .filter((h) => h.id === activeHotspot)
                  .map((hotspot) => (
                    <div
                      key={hotspot.id}
                      className="bg-card/95 backdrop-blur-xl border border-primary/30 rounded-xl p-6 shadow-2xl shadow-primary/10"
                    >
                      <div className="flex items-start justify-between gap-4">
                        <div className="flex items-center gap-3">
                          <div className="w-12 h-12 rounded-lg bg-primary/20 flex items-center justify-center">
                            <hotspot.icon className="w-6 h-6 text-primary" />
                          </div>
                          <div>
                            <h3 className="font-semibold text-lg text-primary">{hotspot.title}</h3>
                            <p className="text-muted-foreground mt-1">{hotspot.description}</p>
                          </div>
                        </div>
                        <button
                          onClick={() => setActiveHotspot(null)}
                          className="p-2 rounded-full hover:bg-secondary transition-colors"
                        >
                          <X className="w-5 h-5 text-muted-foreground" />
                        </button>
                      </div>
                    </div>
                  ))}
              </motion.div>
            )}
          </AnimatePresence>
        </motion.div>

        {/* Component Cards Below */}
        <div className="grid sm:grid-cols-2 lg:grid-cols-5 gap-4 mt-12">
          {hotspots.map((hotspot, index) => (
            <motion.button
              key={hotspot.id}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1, duration: 0.5 }}
              viewport={{ once: true }}
              onClick={() => setActiveHotspot(hotspot.id)}
              className={`p-4 rounded-xl border text-left transition-all duration-300 ${
                activeHotspot === hotspot.id
                  ? "bg-primary/20 border-primary"
                  : "bg-card/50 border-border/50 hover:border-primary/50"
              }`}
            >
              <hotspot.icon className={`w-6 h-6 mb-2 ${activeHotspot === hotspot.id ? "text-primary" : "text-muted-foreground"}`} />
              <h4 className="font-medium text-sm">{hotspot.title}</h4>
            </motion.button>
          ))}
        </div>
      </div>
    </section>
  )
}
