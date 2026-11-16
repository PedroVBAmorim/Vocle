import { useState } from "react"
import { Button } from "@/components/ui/button"
import {
  Card,
  CardHeader,
  CardTitle,
  CardDescription,
  CardContent,
} from "@/components/ui/card"

/*
  ADMIN ACTIONS
  Each entry below becomes a button on the admin page.
  Backend team: put the real fetch call inside each `run` function.
  - `buttonText` is the short text shown on the button itself.
  - `run` should return a success message string, or throw an Error with a message.
  - Set `confirm` to a message to make the button ask "Are you sure?" first.
  - To add a new button, copy one of the entries and change it.
*/

async function adminFunction(route) {
  let response
  try{
    response = await fetch(`http://localhost:5000${route}`, {
    method: "POST",
  })
  } catch {
    throw new Error("Could not perform function")
  }
  const data = await response.json()
  if(response.ok) {
    return data.message
  } else {
    throw new Error(data.error || "An error occurred.")
  }
}

const ADMIN_ACTIONS = [
  {
    id: "clear-songs",
    label: "Clear song table",
    buttonText: "Clear",
    description: "Removes every song from the song pool.",
    variant: "destructive",
    confirm: "This will delete every song in the song pool. Continue?",
    run: () => adminFunction("/clearTable"),
  },
  {
    id: "fill-songs",
    label: "Fill song table",
    buttonText: "Fill",
    description: "Loads the latest top songs into the song pool.",
    variant: "default",
    run:  () => adminFunction("/fillSongsTable"),
  },
  {
    id: "daily-song",
    label: "Set today's song",
    buttonText: "Pick song",
    description: "Picks a random song from the pool as today's challenge.",
    variant: "default",
    run: () =>  adminFunction("/insertDailySong"),
  },
]

export default function Admin({ onBack }) {
  // Tracks which button is currently running (only one at a time)
  const [runningId, setRunningId] = useState(null)
  // Result message for each button, e.g. { "fill-songs": { ok: true, text: "Done" } }
  const [statuses, setStatuses] = useState({})

  async function handleClick(action) {
    if (action.confirm && !window.confirm(action.confirm)) return

    setRunningId(action.id)
    setStatuses((prev) => ({ ...prev, [action.id]: null }))

    try {
      const message = await action.run()
      setStatuses((prev) => ({
        ...prev,
        [action.id]: { ok: true, text: message || "Done." },
      }))
    } catch (err) {
      setStatuses((prev) => ({
        ...prev,
        [action.id]: { ok: false, text: err.message || "Something went wrong." },
      }))
    } finally {
      setRunningId(null)
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center p-6">
      <Card className="w-full max-w-lg">
        <CardHeader className="text-center">
          <CardTitle>
            <h1 className="text-2xl font-bold">Admin</h1>
          </CardTitle>
          <CardDescription>Manage the song pool and daily challenge.</CardDescription>
        </CardHeader>

        <CardContent className="flex flex-col gap-4">
          {ADMIN_ACTIONS.map((action) => {
            const status = statuses[action.id]
            const isRunning = runningId === action.id

            return (
              <div
                key={action.id}
                className="flex flex-col gap-2 rounded-lg border p-4 sm:flex-row sm:items-center sm:justify-between"
              >
                <div className="space-y-1">
                  <p className="font-medium">{action.label}</p>
                  <p className="text-sm text-muted-foreground">{action.description}</p>
                  {status && (
                    <p
                      role={status.ok ? "status" : "alert"}
                      className={`text-sm ${status.ok ? "text-green-600" : "text-red-600"}`}
                    >
                      {status.text}
                    </p>
                  )}
                </div>

                <Button
                  type="button"
                  variant={action.variant}
                  disabled={runningId !== null}
                  onClick={() => handleClick(action)}
                  className="sm:w-32"
                >
                  {isRunning ? "Working..." : action.buttonText}
                </Button>
              </div>
            )
          })}

          {onBack && (
            <Button type="button" variant="link" onClick={onBack}>
              Back
            </Button>
          )}
        </CardContent>
      </Card>
    </main>
  )
}
