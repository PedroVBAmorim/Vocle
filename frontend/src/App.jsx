import { useState } from "react"
import Login from "./Login"
import CreateAccount from "./CreateAccount"
import Game from "./Game"

export default function App() {
  const [page, setPage] = useState("login")
  const [userId, setUserId] = useState(null)

  if (page === "game") {
    return <Game userId={userId} />
  }

  if (page === "create-account") {
    return <CreateAccount onBackToLogin={() => setPage("login")} />
  }

  return (
    <Login
      onLogin={(id) => {
        setUserId(id)
        setPage("game")
      }}
      onCreateAccount={() => setPage("create-account")}
    />
  )
}
