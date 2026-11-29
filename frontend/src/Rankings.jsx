import { useEffect, useState } from "react"
import { Button } from "@/components/ui/button"
import {
  Card,
  CardHeader,
  CardTitle,
  CardContent,
} from "@/components/ui/card"

export default function Rankings({ onBack }) {
  const [rankings, setRankings] = useState([])
  const [error, setError] = useState("")

  async function getRankings() {
    try {
      const response = await fetch("http://localhost:5000/api/daily-ranking")
      const data = await response.json()

      if (!response.ok) {
        setError(data.error || "An error occured.")
        return
      }

      setRankings(data)
    } catch {
      setError("An error occured when getting rankings.")
    }
    }

    useEffect(() => {getRankings()}, [])

    return (
        <main className="flex min-h-screen justify-center p-6">
          <Card className="w-full max-w-2xl">
            <CardHeader className="text-center">
              <CardTitle>
                <h1 className="text-2xl font-bold">Today's Leaderboard</h1>
              </CardTitle>
            </CardHeader>
            <CardContent className="flex flex-col gap-4">
              {error ? (
                <p role="alert" className="text-sm text-red-600">
                  {error}
                </p>
              ) : rankings.length === 0 ? (
                <p>No players have won today's challenge yet.</p>
              ) : (
                <div className="max-h-[600px] overflow-y-auto rounded-xl border">
                  <div className="grid grid-cols-[0.6fr_2fr_1fr] gap-2 bg-muted px-4 py-3 text-sm font-semibold">
                    <span>Rank</span>
                    <span>Player</span>
                    <span className="text-right">Guesses</span>
                  </div>

                  {rankings.slice(0, 100).map((player) => (
                    <div key={player.rank} className="grid grid-cols-[0.6fr_2fr_1fr] items-center gap-2 border-t px-4 py-4">
                      <span>#{player.rank}</span>
                      <span className="truncate">{player.username}</span>
                      <span className="text-right">{player.guesses}</span>
                    </div>
                  ))}
                </div>
              )}
              <Button type="button" variant="link" onClick={onBack}>
                Back
              </Button>
            </CardContent>
          </Card>
        </main>
    )
}