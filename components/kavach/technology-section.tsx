"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Brain, Radio, Cpu, Wifi, Cloud, Eye } from "lucide-react"
import { motion } from "framer-motion"

const technologies = [
  {
    icon: Eye,
    title: "AI Animal Detection",
    description: "Computer vision detects animals entering farmland using advanced YOLO models trained on wildlife datasets.",
    tech: "YOLOv8, TensorFlow",
  },
  {
    icon: Radio,
    title: "Ultrasonic Repelling System",
    description: "Adaptive ultrasonic frequencies repel animals safely without causing harm to wildlife or humans.",
    tech: "Custom Hardware",
  },
  {
    icon: Cpu,
    title: "Solar Powered Hardware",
    description: "The device runs on solar energy for continuous 24/7 operation in remote farm locations.",
    tech: "Solar Panel, LiPo Battery",
  },
  {
    icon: Wifi,
    title: "IoT Monitoring",
    description: "Farmers receive real-time alerts and detection images on their mobile devices instantly.",
    tech: "LoRa, WiFi, GSM",
  },
  {
    icon: Brain,
    title: "Edge AI Processing",
    description: "On-device processing for low latency response without requiring internet connectivity.",
    tech: "Raspberry Pi, Jetson Nano",
  },
  {
    icon: Cloud,
    title: "Cloud Analytics",
    description: "Historical data analysis and predictive insights through cloud-based dashboard.",
    tech: "AWS IoT, Firebase",
  },
]

export function TechnologySection() {
  return (
    <section id="technology" className="py-24 relative overflow-hidden">
      <div className="absolute inset-0 bg-gradient-to-b from-background via-secondary/20 to-background" />
      
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <motion.div 
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <h2 className="text-3xl sm:text-4xl lg:text-5xl font-bold mb-4">
            Technology <span className="text-primary">Stack</span>
          </h2>
          <p className="text-muted-foreground max-w-2xl mx-auto text-lg">
            Built with cutting-edge technologies for reliable and efficient crop protection
          </p>
        </motion.div>

        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {technologies.map((tech, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, y: 30 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1, duration: 0.5 }}
              viewport={{ once: true }}
            >
              <Card className="h-full bg-card/50 backdrop-blur border-border/50 hover:border-primary/50 transition-all duration-300 group hover:-translate-y-1 hover:shadow-lg hover:shadow-primary/10">
                <CardHeader>
                  <div className="flex items-center gap-4">
                    <motion.div 
                      whileHover={{ scale: 1.1, rotate: 5 }}
                      className="w-12 h-12 rounded-lg bg-primary/10 flex items-center justify-center group-hover:bg-primary/20 transition-colors"
                    >
                      <tech.icon className="w-6 h-6 text-primary" />
                    </motion.div>
                    <div>
                      <CardTitle className="text-lg">{tech.title}</CardTitle>
                      <span className="text-xs text-primary/80 font-mono">{tech.tech}</span>
                    </div>
                  </div>
                </CardHeader>
                <CardContent>
                  <p className="text-sm text-muted-foreground leading-relaxed">{tech.description}</p>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </div>

        {/* Tech Animation */}
        <motion.div 
          initial={{ opacity: 0, scale: 0.8 }}
          whileInView={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.3, duration: 0.6 }}
          viewport={{ once: true }}
          className="mt-16 flex justify-center"
        >
          <div className="relative w-64 h-64">
            {/* Glowing Background */}
            <div className="absolute inset-0 bg-primary/5 rounded-full blur-3xl" />
            
            {/* Central Hub */}
            <div className="absolute inset-0 flex items-center justify-center">
              <motion.div 
                animate={{ scale: [1, 1.05, 1] }}
                transition={{ duration: 3, repeat: Infinity }}
                className="w-20 h-20 rounded-full bg-primary/20 flex items-center justify-center border border-primary/30 shadow-lg shadow-primary/20"
              >
                <Brain className="w-10 h-10 text-primary" />
              </motion.div>
            </div>
            
            {/* Orbiting Elements */}
            <motion.div 
              animate={{ rotate: 360 }}
              transition={{ duration: 30, repeat: Infinity, ease: "linear" }}
              className="absolute inset-0"
            >
              <div className="absolute top-0 left-1/2 -translate-x-1/2 w-10 h-10 rounded-full bg-card border border-primary/30 flex items-center justify-center shadow-md">
                <Eye className="w-5 h-5 text-primary" />
              </div>
            </motion.div>
            <motion.div 
              animate={{ rotate: -360 }}
              transition={{ duration: 25, repeat: Infinity, ease: "linear" }}
              className="absolute inset-0"
            >
              <div className="absolute bottom-0 left-1/2 -translate-x-1/2 w-10 h-10 rounded-full bg-card border border-primary/30 flex items-center justify-center shadow-md">
                <Radio className="w-5 h-5 text-primary" />
              </div>
            </motion.div>
            <motion.div 
              animate={{ rotate: 360 }}
              transition={{ duration: 35, repeat: Infinity, ease: "linear" }}
              className="absolute inset-0"
            >
              <div className="absolute top-1/2 left-0 -translate-y-1/2 w-10 h-10 rounded-full bg-card border border-primary/30 flex items-center justify-center shadow-md">
                <Wifi className="w-5 h-5 text-primary" />
              </div>
            </motion.div>
            <motion.div 
              animate={{ rotate: -360 }}
              transition={{ duration: 40, repeat: Infinity, ease: "linear" }}
              className="absolute inset-0"
            >
              <div className="absolute top-1/2 right-0 -translate-y-1/2 w-10 h-10 rounded-full bg-card border border-primary/30 flex items-center justify-center shadow-md">
                <Cloud className="w-5 h-5 text-primary" />
              </div>
            </motion.div>
          </div>
        </motion.div>
      </div>
    </section>
  )
}
