import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import {
  Card,
  CardHeader,
  CardTitle,
  CardDescription,
  CardContent,
} from "@/components/ui/card"

export default function Login({ onLogin, onCreateAccount }) {
    function handleSubmit(event) {
    event.preventDefault()
    onLogin()
  }

  return (
    <main className="flex min-h-screen items-center justify-center p-6">
      <Card className="w-full max-w-sm">
        <CardHeader className="text-center">
          <CardTitle>
            <h1 className="text-2xl font-bold">Log in to Vocle</h1>
          </CardTitle>
          <CardDescription>
            Your daily song challenge awaits.
          </CardDescription>
        </CardHeader>

        <CardContent>
          <form onSubmit={handleSubmit} className="flex flex-col gap-5">
            <div className="space-y-2">
              <label htmlFor="email" className="text-sm font-medium">
                Email
              </label>
              <Input
                id="email"
                name="email"
                type="email"
                placeholder="you@example.com"
                autoComplete="email"
                required
              />
            </div>

            <div className="space-y-2">
              <label htmlFor="password" className="text-sm font-medium">
                Password
              </label>
              <Input
                id="password"
                name="password"
                type="password"
                placeholder="Enter your password"
                autoComplete="current-password"
                required
              />
            </div>

            <Button type="submit" className="w-full">
              Log in
            </Button>
          </form>

        <div className="mt-4 text-center">
          <p className="text-sm text-muted-foreground">
            Don’t have an account?
          </p>
          <Button
            type="button"
            variant="link"
            onClick={onCreateAccount}
          >
            Create an account
          </Button>
        </div>
        </CardContent>
      </Card>
    </main>
  )
}