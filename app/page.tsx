import { Navbar } from "@/components/kavach/navbar"
import { HeroSection } from "@/components/kavach/hero-section"
import { ArchitectureSection } from "@/components/kavach/architecture-section"
import { ProblemSection } from "@/components/kavach/problem-section"
import { SolutionSection } from "@/components/kavach/solution-section"
import { WorkflowSection } from "@/components/kavach/workflow-section"
import { ProductSection } from "@/components/kavach/product-section"
import { TechnologySection } from "@/components/kavach/technology-section"
import { FeaturesSection } from "@/components/kavach/features-section"
import { ValidationSection } from "@/components/kavach/validation-section"
import { CompetitiveSection } from "@/components/kavach/competitive-section"
import { ImpactSection } from "@/components/kavach/impact-section"
import { BusinessSection } from "@/components/kavach/business-section"
import { MarketSection } from "@/components/kavach/market-section"
import { RoadmapSection } from "@/components/kavach/roadmap-section"
import { TeamSection } from "@/components/kavach/team-section"
import { ContactSection } from "@/components/kavach/contact-section"
import { Footer } from "@/components/kavach/footer"

export default function KavachPage() {
  return (
    <main className="min-h-screen bg-background overflow-x-hidden">
      <Navbar />
      <HeroSection />
      <ArchitectureSection />
      <ProblemSection />
      <SolutionSection />
      <WorkflowSection />
      <ProductSection />
      <TechnologySection />
      <FeaturesSection />
      <ValidationSection />
      <CompetitiveSection />
      <ImpactSection />
      <BusinessSection />
      <MarketSection />
      <RoadmapSection />
      <TeamSection />
      <ContactSection />
      <Footer />
    </main>
  )
}
