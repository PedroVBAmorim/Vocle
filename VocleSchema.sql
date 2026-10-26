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
    user_id INT AUTO_INCREMENT PRIMARY KEY
);

/*
Create songdata table which will take metadata from the Itunes API.
Attributes are self explainatory mostly. preview_url from API and is the link to the song preview. song_id is primary key which
also auto increments 
*/
create table SongData (
    title varchar(50) NOT NULL,
    artist varchar(50) NOT NULL,
    preview_url varchar(400) NOT NULL,
    song_id int auto_increment,
    primary key(song_id)
);

/*
DailySong is a subclass of songdata. Inherits other attributes and uses the foreign key of song_id from songdata. Also has additional 
attribute for challenge_date.
Insertion into dailysongdata requires something like:
VALUES
(1, '2026-10-03') 
First parameter is associated song id.
*/
create table DailySongData (
    song_id INT,
    challenge_date date UNIQUE,
    PRIMARY KEY(song_id,challenge_date),
    FOREIGN KEY (song_id) REFERENCES songdata(song_id)
);

/*
Create dailyresults table with primary composite key from the keys of users and dailysongdata. Includes attributes of int guesses, 
boolean win, time datatype guess_time
*/
CREATE TABLE DailyResults (
    user_id INT,
    song_id INT,
    result_date DATE,
    guesses INT DEFAULT 0,
    won BOOL,
    guess_time TIME(2),
    PRIMARY KEY (user_id, song_id, result_date),
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (song_id, result_date) REFERENCES DailySongData(song_id, challenge_date)
);
