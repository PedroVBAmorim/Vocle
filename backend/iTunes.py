import requests
#from datetime import date

SEARCH_URL = "https://itunes.apple.com/search"
LOOKUP_URL = "https://itunes.apple.com/lookup"
CHART_URL = "https://rss.marketingtools.apple.com/api/v2/us/music/most-played/100/songs.json"

# Both APIs identify songs by the same track_ID because they are both from Apple.
# LOOKUP_URL is used to get the preview URL and CHART_URL is used to get the top 100 songs.
# SEARCH_URL is used to search for songs based on a search term. Will be useful when user guesses a song by typing.

def search_itunes(term, limit=10): #Search iTunes for a song based on search term and return a list of song matches.
    response = requests.get(SEARCH_URL, params={"term": term, "media": "music", "entity": "song", "limit": limit}, timeout=10)

    response.raise_for_status()  # Unsuccessful requests will raise error
    results = response.json().get("results", [])

    results_list = []
    for result in results:
        if(result.get("previewUrl")):
            results_list.append({
                "name" : result.get("trackName"),
                "artist" : result.get("artistName"),
                "preview" : result.get("previewUrl"),
            })
    return results_list # returns list of song matches with name, artist, and preview url

def lookup_itunes(track_id): #Lookup iTunes for a song based on track_id and return that song. Should always be 1 song because of unique track_id or 0 for no match.
    response = requests.get(LOOKUP_URL, params={"id": track_id}, timeout=10)

    response.raise_for_status()  # Unsuccessful requests will raise error
    results = response.json().get("results", [])

    if not results or not results[0].get("previewUrl"): #No match or no preview URL, 
        return None
    match = results[0]
    return { # When there is a match, return a dictionary with keys of song's name, artist, and preview url.
        "name" : match.get("trackName"),
        "artist" : match.get("artistName"),
        "preview" : match.get("previewUrl"),
    }

def get_top_100():
    response = requests.get(CHART_URL, timeout=10)
    response.raise_for_status()
    return response.json().get("feed", {}).get("results", []) 



    