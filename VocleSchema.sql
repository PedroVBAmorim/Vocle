CREATE DATABASE Vocle;

-- Use Vocle Database
USE Vocle;

/*
Create user table with attributes username, hashed password, 
and a unique user id which is the primary key and auto incremented whenever new user is inserted
*/
CREATE TABLE Users(
    username VARCHAR(15) NOT NULL UNIQUE, 
    hashed_pass VARCHAR(200) NOT NULL,
    id INT AUTO_INCREMENT PRIMARY KEY
);

/*
Create songdata table which will take metadata from the Itunes API.
Attributes are self explainatory mostly. preview_url from API and is the link to the song preview. song_id is primary key which
also auto increments 
*/
create table SongData (
    title varchar(50),
    artist varchar(20),
    preview_url varchar(200),
    song_id int auto_increment,
    primary key(song_id)
);

/*
DailySong is a subclass of songdata. Inherits other attributes and uses the foreign key of song_id from songdata. Also has additional 
attribute for challenge_date.
Insertion into dailysongdata requires something like:
VALUES
(1, 2026-10-03) 
First parameter is associated song id.
*/
create table DailySongData (
    song_id INT,
    challenge_date date UNIQUE,
    FOREIGN KEY (song_id) REFERENCES songdata(song_id)
);
