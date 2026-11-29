//main
import { useState } from "react"
import Login from "./Login"
import CreateAccount from "./CreateAccount"
import Game from "./Game"
import Admin from "./Admin"
import Rankings from "./Rankings"

export default function App() {
  const [page, setPage] = useState("login")
  const [userId, setUserId] = useState(null)
  const [isAdmin, setAdmin] = useState(false)

  function logout() {
    setUserId(null)
    setAdmin(false)
    setPage("login")
}

  if (page === "admin") {
     return <Admin userId={userId} onBack={() => setPage("game")} />
  }

  if (page === "game") {
    return <Game userId={userId} isAdmin={isAdmin} onAdmin={() => setPage("admin")} onLogout={logout} onStats={() => setPage("rankings")}/>
  }

  if (page === "create-account") {
    return <CreateAccount onBackToLogin={() => setPage("login")} />
  }

  if (page === "rankings") {
    return <Rankings onBack={() => setPage("game")} />
  }

  return (
    <Login
      onLogin={(id, admin) => {
        setUserId(id)
        setAdmin(admin)
        setPage("game")
      }}
      onCreateAccount={() => setPage("create-account")}
    />
  )
}


//uncomment below and comment everything else if you want to look at Game and Admin page

// import { useState } from "react"
// import Game from "./Game"
// import Admin from "./Admin"

// // TEMPORARY PREVIEW: skips login and pretends the user is an admin
// export default function App() {
//   const [page, setPage] = useState("game")

//   if (page === "admin") {
//     return <Admin onBack={() => setPage("game")} />
//   }

//   return <Game userId={1} isAdmin={true} onAdmin={() => setPage("admin")} />
// }


//change Login to CreateAccount and comment everything above

// import Login from "./Login"
// export default function App() {
//   return <Login/ >
// }

