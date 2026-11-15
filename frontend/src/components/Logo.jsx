import { AudioLines } from "lucide-react"

// The Vocle logo: waveform icon + wordmark. Same look as the header on the game screen.
export default function Logo({ className = "" }) {
  return (
    <div className={`flex items-center gap-2 ${className}`}>
      <AudioLines className="size-9 text-primary" strokeWidth={2.5} />
      <h1 className="text-4xl font-bold tracking-tight">VOCLE</h1>
    </div>
  )
}
