# Vocle 🎵

## Description

Vocle is a Wordle-inspired music guessing game designed for the everyday person to play a small game through their day to kill time.

Players listen to a short audio clip and then attempt to properly identify the correct song within the given amount of guesses and limited, but incrementally increasing clip lengths. There are a total of 6 opportunities to guess the song correctly and you are given at first 1 second of the song. Get it incorrect, and you will get another chance with 2 seconds provided. Next clip lengths are 4, 7, 11, and 16 seconds.

At the end of your guesses whether you get the song right or wrong, the full 30 second clip of the song will be provided for you to listen to.

If you win the game for the day, you can view the daily rankings where the top 100 people who guess the song in the least amount of time/guesses will be displayed. Ranks reset once the daily song is reset.

Each day has a new song from the recent top 100 songs from iTunes and the song is randomly chosen.

Vocle seeks to be a quick, interactive, and fun way for players to test their music knowledge.

## Features

### Account Creation and Login

Vocle features account creation and login where users have a unique username that can be displayed on the daily rankings if they complete the game for the day. To create an account, users only need to provide a username and password.

### Gameplay

Users are able to start the game with a play button that will play the song clip until a certain point. The text box below allows the user to guess the song and all their guesses will be displayed below in 6 boxes.

Guesses are saved for a user for the day and will remain if they log out and log back in.

### Daily Rankings

Players can navigate to the rankings page on the top right of the game page to see the top 100 players who won the game. Players with the least amount of guesses will be placed at the top.

### Logout

Navigating back to the game page, there is also an option to logout where they will be taken back to the login page.

## Getting Started

Follow these instructions to set up and run Vocle locally.

### 1. Clone the Repository

Clone the repository to your device:

```bash
git clone https://github.com/PedroVBAmorim/Vocle.git
cd Vocle
```

### 2. Set Up MySQL

- Install and set up MySQL on your device if it is not already installed.
- Log into MySQL through your terminal.
- Note your MySQL password, as you will need it for the `.env` file.
- Open `VocleSchema.sql`.
- Run the individual SQL commands in your MySQL terminal to create the database and its tables.

### 3. Install Backend Dependencies

Navigate to the backend directory:

```bash
cd backend
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file within the `backend` folder and add the following variables:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=vocle
DB_PORT=your_mysql_port
```

Replace the values with your own MySQL username, password, and port. The default MySQL username is often `root`.

### 4. Start the Backend

From the backend directory, start the Flask server:

```bash
python app.py
```

Alternatively, on Windows, you can use:

```bash
py app.py
```

### 5. Start the Frontend

Open a **second terminal** and navigate to the frontend directory:

```bash
cd frontend
```

Install the frontend dependencies:

```bash
npm install
```

Start the frontend development server:

```bash
npm run dev
```

Click the localhost link displayed in your terminal after running `npm run dev`. This will take you to the game.

### 6. Create an Account

- Create an account and remember your username and especially your password.
- Log into MySQL again through your terminal.
- Run the following query to make your account an admin:

```sql
UPDATE users
SET admin = 1
WHERE username = 'your_username';
```

Replace `your_username` with the username you used when creating your account.

### 7. Set Up the Daily Song

- Log into the game.
- Press the **Admin** button on the top right to access the admin page.
- Run **Fill Song Table**.
- Then run **Set Today's Song**.

These actions will retrieve data from the APIs and populate the internal database tables. **No API keys are needed.**

### 8. Return to the Game and Play!
