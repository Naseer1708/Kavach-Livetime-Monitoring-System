"use client"

import { useEffect, useState, useRef } from "react"
import Image from "next/image"
import { Card, CardContent } from "@/components/ui/card"
import { Quote, MapPin, Calendar, CheckCircle } from "lucide-react"
import { motion } from "framer-motion"

const farmerQuotes = [
  {
    quote: "Wild boars destroy our crops at night. We lose almost 30% of our harvest every year.",
    farmer: "Local Farmer",
    location: "Chandili, Odisha",
  },
  {
    quote: "Scarecrows only work for a few days. The animals quickly learn they are not real.",
    farmer: "Village Elder",
    location: "Chandili, Odisha",
  },
  {
    quote: "We cannot guard fields the whole night. It is impossible for us to stay awake.",
    farmer: "Agricultural Worker",
    location: "Chandili, Odisha",
  },
]

const fieldPhotos = [
  {
    src: "https://hebbkx1anhila5yf.public.blob.vercel-storage.com/domain%20specialised%20feild%20study%202%20-8oZ4CuGkx1LKZIw80laHwdTdszEyzR.jpg",
    alt: "Field study interaction with farmer in Chandili, Odisha - Team member interviewing local farmer about crop protection challenges",
    date: "06/06/2025",
    location: "BADA, Chandili, Odisha 765017",
  },
  {
    src: "https://hebbkx1anhila5yf.public.blob.vercel-storage.com/domain%20specialised%20feild%20study%202%20-WlwFpnH2Gf0p9z0GsDJ7HUzbglx29o.jpg",
    alt: "Field validation visit in Chandili, Odisha - Team member with local farmer discussing wildlife crop damage",
    date: "07/06/2025",
    location: "Chandili, Odisha 765017",
  },
]

const metrics = [
  { label: "Detection Accuracy", value: 95, suffix: "%" },
  { label: "Crop Damage Reduction", value: 80, suffix: "%" },
  { label: "Autonomous Protection", value: 24, suffix: "/7" },
]

function AnimatedCounter({ value, suffix = "" }: { value: number; suffix?: string }) {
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
    <div ref={ref} className="text-4xl sm:text-5xl font-bold text-primary mb-2">
      {count}{suffix}
    </div>
  )
}

export function ValidationSection() {
  return (
    <section id="validation" className="py-24 relative overflow-hidden">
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
            Field <span className="text-primary">Validation</span>
          </h2>
          <p className="text-muted-foreground max-w-3xl mx-auto text-lg">
            Our team conducted extensive field visits and farmer interviews in Chandili, Odisha 
            to understand real agricultural challenges faced by farming communities.
          </p>
        </motion.div>

        {/* Metrics Cards */}
        <motion.div 
          initial={{ opacity: 0, y: 30 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          viewport={{ once: true }}
          className="grid md:grid-cols-3 gap-6 mb-16"
        >
          {metrics.map((metric, index) => (
            <Card key={index} className="bg-card/50 backdrop-blur border-primary/20 hover:border-primary/50 transition-all">
              <CardContent className="p-8 text-center">
                <AnimatedCounter value={metric.value} suffix={metric.suffix} />
                <div className="text-muted-foreground flex items-center justify-center gap-2">
                  <CheckCircle className="w-4 h-4 text-primary" />
                  {metric.label}
                </div>
              </CardContent>
            </Card>
          ))}
        </motion.div>

        {/* Field Photos */}
        <div className="grid md:grid-cols-2 gap-8 mb-16">
          {fieldPhotos.map((photo, index) => (
            <motion.div 
              key={index} 
              initial={{ opacity: 0, x: index === 0 ? -30 : 30 }}
              whileInView={{ opacity: 1, x: 0 }}
              transition={{ delay: index * 0.2, duration: 0.6 }}
              viewport={{ once: true }}
              className="relative group"
            >
              <div className="relative aspect-[4/3] rounded-2xl overflow-hidden border border-border/50 shadow-xl">
                <Image
                  src={photo.src}
                  alt={photo.alt}
                  fill
                  className="object-cover group-hover:scale-105 transition-transform duration-500"
                />
                <div className="absolute inset-0 bg-gradient-to-t from-background/90 via-background/20 to-transparent" />
                <div className="absolute bottom-4 left-4 right-4">
                  <div className="flex items-center gap-4 text-sm text-foreground/80">
                    <div className="flex items-center gap-1 bg-background/50 backdrop-blur px-2 py-1 rounded">
                      <Calendar className="w-4 h-4 text-primary" />
                      {photo.date}
                    </div>
                    <div className="flex items-center gap-1 bg-background/50 backdrop-blur px-2 py-1 rounded">
                      <MapPin className="w-4 h-4 text-primary" />
                      {photo.location}
                    </div>
                  </div>
                </div>
              </div>
            </motion.div>
          ))}
        </div>

        {/* Farmer Quotes */}
        <motion.div 
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          transition={{ duration: 0.6 }}
          viewport={{ once: true }}
          className="grid md:grid-cols-3 gap-6"
        >
          {farmerQuotes.map((item, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1, duration: 0.5 }}
              viewport={{ once: true }}
            >
              <Card className="h-full bg-card/50 backdrop-blur border-border/50 hover:border-primary/50 transition-all duration-300 hover:-translate-y-1">
                <CardContent className="p-6">
                  <Quote className="w-8 h-8 text-primary/30 mb-4" />
                  <p className="text-foreground italic mb-4 leading-relaxed">&quot;{item.quote}&quot;</p>
                  <div className="border-t border-border/50 pt-4">
                    <p className="font-semibold text-sm">{item.farmer}</p>
                    <p className="text-xs text-muted-foreground flex items-center gap-1 mt-1">
                      <MapPin className="w-3 h-3" />
                      {item.location}
                    </p>
                  </div>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </motion.div>

        {/* Pilot Test Section */}
        <motion.div 
          initial={{ opacity: 0, y: 30 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          viewport={{ once: true }}
          className="mt-20"
        >
          <div className="text-center mb-12">
            <h3 className="text-2xl sm:text-3xl font-bold mb-4">
              Pilot <span className="text-primary">Testing Results</span>
            </h3>
            <p className="text-muted-foreground max-w-2xl mx-auto">
              Pilot testing of the KAVACH system was conducted in a small farm area where the system 
              detected animal movement and activated ultrasonic signals to repel them successfully.
            </p>
          </div>

          <div className="grid md:grid-cols-3 gap-6">
            {[
              { label: "Test Duration", value: "2 Weeks" },
              { label: "Detection Accuracy", value: "94%" },
              { label: "Successful Repelling", value: "89%" },
            ].map((stat, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, scale: 0.9 }}
                whileInView={{ opacity: 1, scale: 1 }}
                transition={{ delay: index * 0.1, duration: 0.5 }}
                viewport={{ once: true }}
              >
                <Card className="bg-primary/5 backdrop-blur border-primary/20 hover:border-primary/40 transition-all">
                  <CardContent className="p-6 text-center">
                    <div className="text-3xl font-bold text-primary mb-2">{stat.value}</div>
                    <div className="text-sm text-muted-foreground">{stat.label}</div>
                  </CardContent>
                </Card>
              </motion.div>
            ))}
          </div>
        </motion.div>
      </div>
    </section>
  )
}
