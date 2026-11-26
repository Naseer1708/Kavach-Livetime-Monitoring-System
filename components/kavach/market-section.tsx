"use client"

import { Card, CardContent } from "@/components/ui/card"

const marketData = [
  {
    label: "TAM",
    title: "Total Addressable Market",
    description: "Global crop protection technology market",
    value: "$65B",
    color: "from-primary/30 to-primary/10",
    size: "w-full",
  },
  {
    label: "SAM",
    title: "Serviceable Available Market",
    description: "Farmers facing wildlife crop damage in developing countries",
    value: "$12B",
    color: "from-primary/40 to-primary/20",
    size: "w-3/4",
  },
  {
    label: "SOM",
    title: "Serviceable Obtainable Market",
    description: "Initial regional deployment in India",
    value: "$800M",
    color: "from-primary/50 to-primary/30",
    size: "w-1/2",
  },
]

export function MarketSection() {
  return (
    <section className="py-24 relative overflow-hidden">
      <div className="absolute inset-0 bg-gradient-to-b from-background via-secondary/20 to-background" />
      
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-3xl sm:text-4xl font-bold mb-4">
            Market <span className="text-primary">Analysis</span>
          </h2>
          <p className="text-muted-foreground max-w-2xl mx-auto">
            A massive opportunity in the agricultural technology sector
          </p>
        </div>

        <div className="grid lg:grid-cols-2 gap-12 items-center">
          {/* Market Size Visualization */}
          <div className="space-y-6">
            {marketData.map((market, index) => (
              <div key={index} className={`${market.size} mx-auto`}>
                <Card className={`bg-gradient-to-r ${market.color} border-0`}>
                  <CardContent className="p-6">
                    <div className="flex items-center justify-between">
                      <div>
                        <span className="text-xs font-bold text-primary uppercase tracking-wider">
                          {market.label}
                        </span>
                        <h3 className="text-lg font-semibold mt-1">{market.title}</h3>
                        <p className="text-sm text-muted-foreground mt-1">{market.description}</p>
                      </div>
                      <div className="text-3xl font-bold text-primary">{market.value}</div>
                    </div>
                  </CardContent>
                </Card>
              </div>
            ))}
          </div>

          {/* Market Insights */}
          <div className="space-y-6">
            <Card className="bg-card/50 backdrop-blur border-border/50">
              <CardContent className="p-6">
                <h3 className="text-xl font-semibold mb-4">Market Opportunity</h3>
                <ul className="space-y-4">
                  {[
                    "Growing demand for sustainable farming solutions",
                    "Government initiatives supporting smart agriculture",
                    "Increasing awareness about wildlife-friendly farming",
                    "Rising adoption of IoT in agriculture sector",
                    "Expanding rural connectivity infrastructure",
                  ].map((item, index) => (
                    <li key={index} className="flex items-start gap-3 text-sm text-muted-foreground">
                      <span className="w-2 h-2 rounded-full bg-primary mt-1.5 flex-shrink-0" />
                      {item}
                    </li>
                  ))}
                </ul>
              </CardContent>
            </Card>

            <div className="grid grid-cols-2 gap-4">
              <Card className="bg-card/50 backdrop-blur border-border/50">
                <CardContent className="p-4 text-center">
                  <div className="text-2xl font-bold text-primary">15%</div>
                  <div className="text-xs text-muted-foreground mt-1">Annual Growth Rate</div>
                </CardContent>
              </Card>
              <Card className="bg-card/50 backdrop-blur border-border/50">
                <CardContent className="p-4 text-center">
                  <div className="text-2xl font-bold text-primary">2030</div>
                  <div className="text-xs text-muted-foreground mt-1">Projected Breakeven</div>
                </CardContent>
              </Card>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
