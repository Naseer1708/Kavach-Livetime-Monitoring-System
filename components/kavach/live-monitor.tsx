"use client"

import { useEffect, useState } from "react"
import { Video, Wifi, WifiOff } from "lucide-react"

const API = process.env.NEXT_PUBLIC_KAVACH_API_URL || "http://localhost:8000"

type Status = { camera: boolean; model_loaded: boolean; detections: { name: string; confidence: number }[]; message?: string }

export function LiveMonitor() {
  const [status, setStatus] = useState<Status>({ camera: false, model_loaded: false, detections: [], message: "Connecting to KAVACH backend…" })
  useEffect(() => {
    let mounted = true
    const poll = async () => {
      try {
        const response = await fetch(`${API}/status`, { cache: "no-store" })
        const data = await response.json()
        if (mounted) setStatus(data)
      } catch {
        if (mounted) setStatus({ camera: false, model_loaded: false, detections: [], message: "Backend not connected. Start the Python server." })
      }
    }
    poll()
    const timer = setInterval(poll, 1200)
    return () => { mounted = false; clearInterval(timer) }
  }, [])

  return (
    <div className="relative w-full aspect-[4/3] max-w-xl mx-auto overflow-hidden rounded-2xl border border-primary/30 bg-black shadow-[0_0_60px_rgba(34,197,94,0.10)]">
      <img src={`${API}/video_feed`} alt="KAVACH live camera feed with AI animal detection" className="absolute inset-0 h-full w-full object-contain" />
      <div className="absolute left-3 top-3 flex items-center gap-2 rounded-full border border-white/10 bg-black/70 px-3 py-1.5 text-xs text-white">
        <span className={`h-2 w-2 rounded-full ${status.camera && status.model_loaded ? "bg-green-400 animate-pulse" : "bg-amber-400"}`} />
        {status.camera && status.model_loaded ? "LIVE" : "CONNECTING"}
      </div>
      <div className="absolute right-3 top-3 rounded-md border border-white/10 bg-black/70 px-2 py-1 text-xs text-white">
        {status.camera ? <Wifi className="inline h-3 w-3 mr-1" /> : <WifiOff className="inline h-3 w-3 mr-1" />}
        {status.camera ? "Camera online" : "Camera offline"}
      </div>
      <div className="absolute inset-x-3 bottom-3 rounded-lg border border-white/10 bg-black/75 p-3 text-sm text-white backdrop-blur-sm">
        <div className="mb-1 flex items-center gap-2 font-medium"><Video className="h-4 w-4 text-green-400"/>AI Monitoring</div>
        {!status.model_loaded && <p className="text-xs text-amber-200">Model not loaded — place best.pt in backend/models/ or set KAVACH_MODEL.</p>}
        {status.message && <p className="text-xs text-white/70">{status.message}</p>}
        {status.detections.length === 0 && status.model_loaded && <p className="text-xs text-white/70">No animals detected in the latest frame.</p>}
        {status.detections.slice(0, 3).map((d, i) => <p key={`${d.name}-${i}`} className="text-xs text-green-200">{d.name} · {(d.confidence * 100).toFixed(1)}%</p>)}
      </div>
      <div className="pointer-events-none absolute inset-0"><div className="absolute -left-1 -top-1 h-8 w-8 rounded-tl-xl border-l-2 border-t-2 border-primary/60"/><div className="absolute -right-1 -top-1 h-8 w-8 rounded-tr-xl border-r-2 border-t-2 border-primary/60"/><div className="absolute -left-1 -bottom-1 h-8 w-8 rounded-bl-xl border-l-2 border-b-2 border-primary/60"/><div className="absolute -right-1 -bottom-1 h-8 w-8 rounded-br-xl border-r-2 border-b-2 border-primary/60"/></div>
    </div>
  )
}
