import {
  Card,
  CardHeader,
  CardTitle,
  CardDescription,
  CardContent,
} from "@/components/ui/card"

export default function Result({ won, attempt, song }) {
  return (
    <Card className="mt-6">
      <CardHeader className="text-center">
        <CardTitle>
          <h2 className="text-2xl font-bold">
            {won ? "You got it!" : "Better luck tomorrow"}
          </h2>
        </CardTitle>
        <CardDescription>
          {won ? `Solved in ${attempt} of 6 attempts.` : "You used all 6 attempts."}
        </CardDescription>
      </CardHeader>
      <CardContent className="text-center">
        <p className="text-lg font-medium">{song.title}</p>
        <p className="text-sm text-muted-foreground">{song.artist}</p>
        <p className="mt-3 text-sm text-muted-foreground">Come back tomorrow for a new song.</p>
      </CardContent>
    </Card>
  )
}
