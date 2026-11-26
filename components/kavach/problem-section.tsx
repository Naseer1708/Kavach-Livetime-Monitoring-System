"use client"

import { useEffect, useState, useRef } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { AlertTriangle, Target, Eye, TrendingDown } from "lucide-react"
import { motion } from "framer-motion"

const problems = [
  {
    icon: AlertTriangle,
    title: "Animal Damage",
    description: "Wild boars, monkeys and other animals destroy crops causing large losses to farmers across India.",
  },
  {
    icon: Target,
    title: "Ineffective Traditional Methods",
    description: "Scarecrows, fences and noise deterrents stop working as animals adapt to these static solutions.",
  },
  {
    icon: Eye,
    title: "Lack of Monitoring",
    description: "Farmers cannot monitor fields 24/7 especially at night when most animal intrusions occur.",
  },
  {
    icon: TrendingDown,
    title: "Financial Losses",
    description: "Crop damage results in severe economic losses, affecting farmer livelihoods and food security.",
  },
]

const stats = [
  { value: 40, suffix: "%", label: "Crop Damage by Wildlife" },
  { value: 70, suffix: "%", label: "Farmers Affected" },
  { value: 50000, prefix: "₹", suffix: " Cr", label: "Annual Loss in India" },
  { value: 24, suffix: "/7", label: "Protection Needed" },
]

function AnimatedCounter({ value, prefix = "", suffix = "" }: { value: number; prefix?: string; suffix?: string }) {
  const [count, setCount] = useState(0)
  const ref = useRef<HTMLDivElement>(null)
  const [hasAnimated, setHasAnimated] = useState(false)

  useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting && !hasAnimated) {
          setHasAnimated(true)
          let start = 0
          const duration = 2000
          const increment = value / (duration / 16)
          
          const timer = setInterval(() => {
            start += increment
            if (start >= value) {
              setCount(value)
              clearInterval(timer)
            } else {
              setCount(Math.floor(start))
            }
          }, 16)
        }
      },
      { threshold: 0.5 }
    )

    if (ref.current) observer.observe(ref.current)
    return () => observer.disconnect()
  }, [value, hasAnimated])

  return (
    <div ref={ref} className="text-2xl sm:text-3xl lg:text-4xl font-bold text-primary mb-1">
      {prefix}{count.toLocaleString()}{suffix}
    </div>
  )
}

export function ProblemSection() {
  return (
    <section id="problem" className="py-24 relative">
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
            The <span className="text-destructive">Problem</span>
          </h2>
          <p className="text-muted-foreground max-w-2xl mx-auto text-lg">
            Farmers across India face significant challenges protecting their crops from wildlife, 
            leading to substantial economic losses every year.
          </p>
        </motion.div>

        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {problems.map((problem, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, y: 30 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1, duration: 0.5 }}
              viewport={{ once: true }}
            >
              <Card className="h-full bg-card/50 backdrop-blur border-border/50 hover:border-destructive/50 transition-all duration-300 group hover:-translate-y-1">
                <CardHeader>
                  <div className="w-12 h-12 rounded-lg bg-destructive/10 flex items-center justify-center mb-4 group-hover:bg-destructive/20 transition-colors">
                    <problem.icon className="w-6 h-6 text-destructive" />
                  </div>
                  <CardTitle className="text-lg">{problem.title}</CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="text-sm text-muted-foreground leading-relaxed">{problem.description}</p>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </div>

        {/* Animated Stats */}
        <motion.div 
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          transition={{ delay: 0.4 }}
          viewport={{ once: true }}
          className="mt-16 grid grid-cols-2 md:grid-cols-4 gap-8"
        >
          {stats.map((stat, index) => (
            <div key={index} className="text-center p-6 rounded-xl bg-card/30 border border-border/30">
              <AnimatedCounter value={stat.value} prefix={stat.prefix} suffix={stat.suffix} />
              <div className="text-xs sm:text-sm text-muted-foreground">{stat.label}</div>
            </div>
          ))}
        </motion.div>
      </div>
    </section>
  )
}
