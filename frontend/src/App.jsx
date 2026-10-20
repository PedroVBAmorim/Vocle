import { useState } from "react"
import Login from "./Login"
import CreateAccount from "./CreateAccount"
import Game from "./Game"

export default function App() {
  const [page, setPage] = useState("login")

  if (page === "game") {
    return <Game />
  }

  if (page === "create-account") {
    return (
      <CreateAccount
        onBackToLogin={() => setPage("login")}
      />
    )
  }

  return (
    <Login
      onLogin={() => setPage("game")}
      onCreateAccount={() => setPage("create-account")}
    />
  )
}