import { useState, useEffect } from "react"
import {
  MP3Player,
  MP3PlayerPlay,
  MP3PlayerTime,
  MP3PlayerScrubber,
} from "@/components/ui/mp3-player"
import {
  InputGroup,
  InputGroupAddon,
  InputGroupInput,
} from "@/components/ui/input-group"
import { Button } from "@/components/ui/button"
import { Search, SkipForward, Shield, AudioLines, ChartNoAxesColumn, LogOut } from "lucide-react"
import Result from "./Result"

// e.g. "Nov 15"
const today = new Date().toLocaleDateString("en-US", { month: "short", day: "numeric" })

// Seconds revealed on each attempt. Keep in sync with CLIP_LENGTHS in backend/app.py
const CLIP_LENGTHS = [1, 2, 4, 7, 11, 16]
const MAX_CLIP = CLIP_LENGTHS[CLIP_LENGTHS.length - 1]
const PREVIEW_LENGTH = 30

export default function Game({ userId, isAdmin, onAdmin, onStats, onLogout}) {
  const [guess, setGuess] = useState("")
  const [attempts, setAttempts] = useState([])
  const [result, setResult] = useState(null)
  const [error, setError] = useState("")
  const [dailySong, setDailySong] = useState(null)

const revealed = result
  ? undefined
  : CLIP_LENGTHS[Math.min(attempts.length, CLIP_LENGTHS.length - 1)]

  async function submit(text) {
    if (!text.trim() || result) return

    try {
      const response = await fetch("http://localhost:5000/api/daily-song/guess", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ guess: text, user_id: userId }),
      })
      const data = await response.json()

      if (response.status === 409) {
        setResult({ ...data, attempt: data.attempts })
        return
      }
      if (!response.ok) {
        setError(data.error || "Something went wrong.")
        return
      }

      setError("")
      setGuess("")
      setAttempts((prev) => [...prev, { text, correct: data.correct }])
      if (data.game_over) setResult(data)
    } catch {
      setError("Could not reach the server.")
    }
  }

  async function getDailySong() {
    try {
      const response = await fetch("http://localhost:5000/api/daily-song", {
        method: "GET",
      })
      const data = await response.json()

      if(response.ok) {
        setError("")
        setDailySong(data)
      }
      else {
        setError(data.error || "Could not load today's song.")
      }
    } catch {
      setError("Error when trying to load the song")
    }
  }

  useEffect(() => {getDailySong()}, [])

  useEffect(() => {
  if (!userId) return

  async function checkDailyResult() {
    try {
      const response = await fetch(
        `http://localhost:5000/api/daily-result/${userId}`
      )

      const data = await response.json()

      if (!response.ok) {
        setError(data.error || "Could not check today's result.")
        return
      }

      setAttempts(data.history || [])

      if (data.completed) {
        setResult({
          correct: data.won,
          attempt: data.guesses,
          song: data.song,
        })
      }
    } catch {
      setError("Could not check today's result.")
    }
  }

  checkDailyResult()
}, [userId])

  return (
    <main className="flex min-h-screen items-center justify-center p-6">
      <div className="w-full max-w-xl">
        <header className="mb-8 grid grid-cols-[1fr_auto_1fr] items-center gap-y-1">
          {/* Empty left column keeps the logo centered */}
          <div />

          <div className="flex items-center gap-2">
            <AudioLines className="size-9 text-primary" strokeWidth={2.5} />
            <h1 className="text-4xl font-bold tracking-tight">VOCLE</h1>
          </div>

          <div className="flex items-center justify-end gap-1">
            {isAdmin && (
              <Button
                type="button"
                variant="ghost"
                size="icon-lg"
                aria-label="Admin"
                title="Admin"
                onClick={onAdmin}
              >
                <Shield className="size-5" />
              </Button>
            )}
            <Button
              type="button"
              variant="ghost"
              size="icon-lg"
              aria-label="Stats"
              title="Stats"
              onClick={onStats}
            >
              <ChartNoAxesColumn className="size-5" />
            </Button>

            <Button
              type="button"
              variant="ghost"
              size="icon-lg"
              aria-label="Logout"
              title="Logout"
              onClick={onLogout}
            >
              <LogOut className="size-5" />
            </Button>
            
          </div>

          {/* Date sits on its own row, under the logo */}
          <p className="col-start-2 text-center text-sm text-muted-foreground">{today}</p>
        </header>

        <div className="mb-6"></div>

        <div className="mb-6">
          {dailySong ? (
            <MP3Player src={dailySong.preview_url} limit={revealed} className="flex-col gap-4 border-0 bg-transparent p-0">
              <MP3PlayerPlay className="size-20 bg-primary text-primary-foreground hover:bg-primary/80 [&>span]:size-9 [&_svg]:size-9" />
              <div className="flex w-full items-center gap-2.5 rounded-xl border border-border bg-card p-2.5">
                <MP3PlayerTime />
                <div className="relative min-w-0 flex-1">
                  <MP3PlayerScrubber className="w-full" />
                  {/* Divider lines where each attempt's clip ends */}
                  {CLIP_LENGTHS.map((seconds) => (
                    <span
                      key={seconds}
                      className="pointer-events-none absolute top-1/2 h-3 w-0.5 -translate-x-1/2 -translate-y-1/2 rounded-full bg-muted-foreground/60"
                      style={{ left: `${(seconds / PREVIEW_LENGTH) * 100}%` }}
                    />
                  ))}
                </div>
                <MP3PlayerTime remaining />
              </div>
            </MP3Player>
          ) : (
           <p className="text-center text-sm text-muted-foreground">
             {error || "Loading today's song..."}
           </p>
         )}
        </div>

        <div className="flex items-center gap-3">
          <InputGroup className="h-12 min-w-0 flex-1">
            <InputGroupInput
              placeholder="Search songs..."
              aria-label="Search songs"
              value={guess}
              disabled={!!result}
              onChange={(e) => setGuess(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") submit(guess)
              }}
            />
            <InputGroupAddon>
              <Search />
            </InputGroupAddon>
          </InputGroup>

          <Button
            type="button"
            variant="outline"
            className="h-12 shrink-0 px-5"
            disabled={!!result}
            onClick={() => submit("Skipped")}
          >
            <SkipForward data-icon="inline-start" />
            Skip
          </Button>
        </div>

        {error && (
          <p role="alert" className="mt-3 text-sm text-red-600">
            {error}
          </p>
        )}

        <ol className="mt-6 flex list-none flex-col gap-3 p-0">
          {[0, 1, 2, 3, 4, 5].map((i) => {
            const a = attempts[i]
            const style = a
              ? a.correct
                ? "border-green-600 text-green-600"
                : "border-red-600 text-red-600"
              : "border-border text-muted-foreground"
            return (
              <li key={i} className={`rounded-xl border px-4 py-3 text-sm ${style}`}>
                {a ? a.text : `Attempt ${i + 1}`}
              </li>
            )
          })}
        </ol>

        {result && (
          <Result won={result.correct} attempt={result.attempt} song={result.song} />
        )}
      </div>
    </main>
  )
}
