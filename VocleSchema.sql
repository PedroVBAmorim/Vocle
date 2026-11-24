CREATE DATABASE IF NOT EXISTS Vocle;

-- Use Vocle Database
USE Vocle;

/*
Create user table with attributes username, hashed password, 
and a unique user id which is the primary key and auto incremented whenever new user is inserted
*/
CREATE TABLE users(
    username VARCHAR(15) NOT NULL UNIQUE, 
    hashed_pass VARCHAR(200) NOT NULL,
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    admin BOOLEAN DEFAULT 0
);

/*
Create songdata table which will take metadata from the Itunes API.
Attributes are self explainatory mostly. preview_url from API and is the link to the song preview. 
No longer identified by and id since the table resets all the time and the ids reset so they mean nothing.
*/
create table SongData (
    title varchar(100) NOT NULL,
    artist varchar(100) NOT NULL,
    preview_url varchar(400) NOT NULL,
    primary key(title, artist)
);

/*
DailySongData will store song of day data based on a specific date. No longer is a subclass of songdata because SongData deals with complete deletions.
*/
create table DailySongData (
    challenge_date date PRIMARY KEY,
    title varchar(100) NOT NULL, 
    artist varchar(100) NOT NULL,
    preview_url varchar(400) NOT NULL
);

/*
Create dailyresults table with primary composite key from the keys of users and dailysongdata. Includes attributes of int guesses, 
boolean win, time datatype guess_time
*/
CREATE TABLE DailyResults (
    user_id INT NOT NULL,
    result_date DATE NOT NULL,
    guesses INT NOT NULL DEFAULT 0,
    won BOOL,
    guess_time TIME(2),
    PRIMARY KEY (user_id, result_date),
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (result_date) REFERENCES DailySongData(challenge_date)
);
