import { useState } from "react"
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
import { Search, SkipForward } from "lucide-react"
import Result from "./Result"

export default function Game({ userId }) {
  const [guess, setGuess] = useState("")
  const [attempts, setAttempts] = useState([])
  const [result, setResult] = useState(null)
  const [error, setError] = useState("")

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

  return (
    <main className="flex min-h-screen items-center justify-center p-6">
      <div className="w-full max-w-xl">
        <h1 className="mb-8 text-center text-3xl font-bold">Vocle</h1>

        <div className="mb-6">
          <MP3Player src="/audio/test-clip.mp3">
            <MP3PlayerPlay />
            <MP3PlayerTime />
            <MP3PlayerScrubber className="flex-1" />
            <MP3PlayerTime remaining />
          </MP3Player>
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
