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

export default function Game() {
  return (
    <main className="flex min-h-screen items-center justify-center p-6">
      <div className="w-full max-w-xl">
        <h1 className="mb-8 text-center text-3xl font-bold">
          Vocle
        </h1>

        {/* audio player button */}        
        <div className="mb-6">
          <MP3Player src="/audio/test-clip.mp3">
            <MP3PlayerPlay />
            <MP3PlayerTime />
            <MP3PlayerScrubber className="flex-1" />
            <MP3PlayerTime remaining />
          </MP3Player>
        </div>

        {/* song search box and skip button */}
        <div className="flex items-center gap-3">
          <InputGroup className="h-12 min-w-0 flex-1">
            <InputGroupInput
              placeholder="Search songs..."
              aria-label="Search songs"
            />
            <InputGroupAddon>
              <Search />
            </InputGroupAddon>
          </InputGroup>

          <Button
            type="button"
            variant="outline"
            className="h-12 shrink-0 px-5"
          >
            <SkipForward data-icon="inline-start" />
            Skip
          </Button>
        </div>

        {/* Attempt boxes */}
        <ol className="mt-6 flex list-none flex-col gap-3 p-0">
          {[1, 2, 3, 4, 5, 6].map((attempt) => (
            <li
              key={attempt}
              className={`rounded-xl border px-4 py-3 text-sm ${
                attempt === 1
                  ? "border-green-600 text-green-600"
                  : "border-border text-muted-foreground"
              }`}
            >
              Attempt {attempt}
            </li>
          ))}
        </ol>
      </div>
    </main>
  )
}