"use client"

import { Check, X, Minus } from "lucide-react"

const methods = [
  {
    name: "Scarecrows",
    automation: "no",
    effectiveness: "low",
    environmental: "safe",
    costEfficiency: "high",
    animalSafety: "safe",
  },
  {
    name: "Fencing",
    automation: "no",
    effectiveness: "medium",
    environmental: "safe",
    costEfficiency: "medium",
    animalSafety: "safe",
  },
  {
    name: "Chemical Sprays",
    automation: "no",
    effectiveness: "medium",
    environmental: "harmful",
    costEfficiency: "low",
    animalSafety: "harmful",
  },
  {
    name: "Basic Electronic Repellents",
    automation: "partial",
    effectiveness: "medium",
    environmental: "safe",
    costEfficiency: "medium",
    animalSafety: "safe",
  },
  {
    name: "KAVACH System",
    automation: "yes",
    effectiveness: "high",
    environmental: "eco-friendly",
    costEfficiency: "high",
    animalSafety: "safe",
    isHighlighted: true,
  },
]

function StatusBadge({ value, type }: { value: string; type: "automation" | "effectiveness" | "environmental" | "costEfficiency" | "animalSafety" }) {
  const getColor = () => {
    if (value === "yes" || value === "high" || value === "safe" || value === "eco-friendly") {
      return "bg-primary/20 text-primary"
    }
    if (value === "no" || value === "low" || value === "harmful") {
      return "bg-destructive/20 text-destructive"
    }
    return "bg-muted text-muted-foreground"
  }

  const getIcon = () => {
    if (value === "yes" || value === "high" || value === "safe" || value === "eco-friendly") {
      return <Check className="w-3 h-3" />
    }
    if (value === "no" || value === "low" || value === "harmful") {
      return <X className="w-3 h-3" />
    }
    return <Minus className="w-3 h-3" />
  }

  return (
    <span className={`inline-flex items-center gap-1 px-2 py-1 rounded text-xs font-medium capitalize ${getColor()}`}>
      {getIcon()}
      {value}
    </span>
  )
}

export function CompetitiveSection() {
  return (
    <section className="py-24 relative">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-3xl sm:text-4xl font-bold mb-4">
            Competitive <span className="text-primary">Analysis</span>
          </h2>
          <p className="text-muted-foreground max-w-2xl mx-auto">
            How KAVACH compares to existing crop protection methods
          </p>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full min-w-[800px]">
            <thead>
              <tr className="border-b border-border">
                <th className="text-left py-4 px-4 font-semibold">Method</th>
                <th className="text-center py-4 px-4 font-semibold">Automation</th>
                <th className="text-center py-4 px-4 font-semibold">Effectiveness</th>
                <th className="text-center py-4 px-4 font-semibold">Environmental Impact</th>
                <th className="text-center py-4 px-4 font-semibold">Cost Efficiency</th>
                <th className="text-center py-4 px-4 font-semibold">Animal Safety</th>
              </tr>
            </thead>
            <tbody>
              {methods.map((method, index) => (
                <tr 
                  key={index}
                  className={`border-b border-border/50 transition-colors ${
                    method.isHighlighted 
                      ? "bg-primary/10 hover:bg-primary/15" 
                      : "hover:bg-muted/50"
                  }`}
                >
                  <td className="py-4 px-4">
                    <span className={`font-medium ${method.isHighlighted ? "text-primary" : ""}`}>
                      {method.name}
                    </span>
                  </td>
                  <td className="text-center py-4 px-4">
                    <StatusBadge value={method.automation} type="automation" />
                  </td>
                  <td className="text-center py-4 px-4">
                    <StatusBadge value={method.effectiveness} type="effectiveness" />
                  </td>
                  <td className="text-center py-4 px-4">
                    <StatusBadge value={method.environmental} type="environmental" />
                  </td>
                  <td className="text-center py-4 px-4">
                    <StatusBadge value={method.costEfficiency} type="costEfficiency" />
                  </td>
                  <td className="text-center py-4 px-4">
                    <StatusBadge value={method.animalSafety} type="animalSafety" />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="mt-8 text-center">
          <p className="text-sm text-muted-foreground">
            KAVACH offers the best combination of automation, effectiveness, and sustainability
          </p>
        </div>
      </div>
    </section>
  )
}
