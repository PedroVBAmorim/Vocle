import { useState } from "react"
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
  const [error, setError] = useState("")  

  async function handleSubmit(event) {
    event.preventDefault()

    const form = new FormData(event.currentTarget)

    try{
      const response = await fetch("http://localhost:5000/validateUser", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          username: form.get("username"),
          password: form.get("password"),
        })
      })
      const data = await response.json()  

      if(response.ok) {
        setError("")
        onLogin(data.user_id)
      } 
      else {
        setError(data.error || "An error occurred.")
      }
    } catch {
      setError("An error occurred while logging in.")
    }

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
              <label htmlFor="username" className="text-sm font-medium">
                Username
              </label>
              <Input
                id="username"
                name="username"
                type="text"
                placeholder="Enter your username"
                autoComplete="username"
                maxLength={15}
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

            {error && (
              <p role="alert" className="text-sm text-red-600">
                {error}
              </p>
            )}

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