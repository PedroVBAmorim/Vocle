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
import Logo from "@/components/Logo"

export default function CreateAccount({ onBackToLogin }) {
  const [error, setError] = useState("")
  const [submitted, setSubmitted] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()

    const form = new FormData(event.currentTarget)

    if (form.get("password") !== form.get("confirmPassword")) {
      setError("Passwords do not match.")
      setSubmitted(false)
      return
    }
    
    // This calls the backend endpoint to insert the user into the database. Must take a username NOT an email. 
    try{
      const response = await fetch("http://localhost:5000/insertUser", { 
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          username: form.get("username"),
          password: form.get("password"),
        })
      })
      const data = await response.json()

      if (response.ok) {
        setError("")
        setSubmitted(true)
      }
      else {
        setError(data.error || "An error occurred.")
        setSubmitted(false)
      }
    } catch {
      setError("An error occurred while creating the account.")
      setSubmitted(false)
    }
  }

  return (
    <main className="flex min-h-screen flex-col items-center justify-center p-6">
      <Logo className="mb-8" />
      <Card className="w-full max-w-sm">
        <CardHeader className="text-center">
          <CardTitle>
            <h1 className="text-2xl font-bold">Create your account</h1>
          </CardTitle>
          <CardDescription>
            Join Vocle to play the daily song challenge.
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
                placeholder="Create a password"
                autoComplete="new-password"
                required
              />
            </div>

            <div className="space-y-2">
              <label
                htmlFor="confirmPassword"
                className="text-sm font-medium"
              >
                Confirm password
              </label>
              <Input
                id="confirmPassword"
                name="confirmPassword"
                type="password"
                placeholder="Enter your password again"
                autoComplete="new-password"
                required
              />
            </div>

            {error && (
              <p role="alert" className="text-sm text-red-600">
                {error}
              </p>
            )}

            {submitted && (
              <p role="status" className="text-sm text-muted-foreground">
                Account created. You can now log in.
              </p>
            )}

            <Button type="submit" className="w-full">
              Create account
            </Button>
          </form>

          <div className="mt-4 text-center">
            <p className="text-sm text-muted-foreground">
              Already have an account?
            </p>
            <Button
              type="button"
              variant="link"
              onClick={onBackToLogin}
            >
              Log in
            </Button>
          </div>
        </CardContent>
      </Card>
    </main>
  )
}