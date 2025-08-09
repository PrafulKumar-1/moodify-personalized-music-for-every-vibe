import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from geopy.geocoders import Nominatim
from datetime import datetime

# Synthetic User Data (replace with actual data loading)
user_data = {
    'user_id': [1, 1, 1, 2, 2, 3, 3, 3, 3],
    'song_id': [101, 102, 103, 201, 202, 301, 302, 101, 102],
    'mood': ['happy', 'sad', 'energetic', 'calm', 'happy', 'sad', 'energetic', 'happy', 'sad'],
    'location': ['New York', 'New York', 'Los Angeles', 'Chicago', 'Chicago', 'London', 'London', 'New York', 'New York'],
    'activity': ['working', 'relaxing', 'exercising', 'reading', 'dancing', 'studying', 'running', 'working', 'relaxing'],
    'timestamp': ['2023-01-01 10:00:00', '2023-01-01 12:00:00', '2023-01-02 15:00:00', '2023-01-03 18:00:00', '2023-01-03 20:00:00', '2023-01-04 09:00:00', '2023-01-04 11:00:00', '2023-01-05 14:00:00', '2023-01-05 16:00:00']
}

user_df = pd.DataFrame(user_data)
user_df['timestamp'] = pd.to_datetime(user_df['timestamp'])

# Synthetic Song Data
song_data = {
    'song_id': [101, 102, 103, 201, 202, 301, 302],
    'genre': ['pop', 'ballad', 'electronic', 'classical', 'pop', 'blues', 'electronic'],
    'artist': ['Artist A', 'Artist B', 'Artist C', 'Artist D', 'Artist A', 'Artist E', 'Artist C']
}

song_df = pd.DataFrame(song_data)

# Location Encoding (using geopy - requires internet connection)
def get_coordinates(location):
    geolocator = Nominatim(user_agent="moodify_app")
    try:
        location_data = geolocator.geocode(location)
        return (location_data.latitude, location_data.longitude) if location_data else (0, 0)
    except:
        return (0,0)

user_df['coordinates'] = user_df['location'].apply(get_coordinates)
user_df['latitude'] = user_df['coordinates'].apply(lambda x: x[0])
user_df['longitude'] = user_df['coordinates'].apply(lambda x: x[1])
user_df = user_df.drop(columns=['coordinates'])

# Feature Engineering (simple one-hot encoding for mood and activity)
user_df = pd.get_dummies(user_df, columns=['mood', 'activity'])

# Collaborative Filtering (User-Based)
def create_user_profile(df):
    user_profile = df.groupby('user_id').mean().fillna(0)
    return user_profile

user_profiles = create_user_profile(user_df.drop(columns=['song_id', 'location', 'timestamp']))

def get_recommendations(user_id, user_profiles, song_df, top_n=3):
    user_similarity = cosine_similarity(user_profiles)
    similar_users = user_similarity[user_id-1].argsort()[::-1][1:top_n+1] # Exclude the user itself

    # Aggregate songs from similar users
    recommended_songs = {}
    for similar_user in similar_users:
        songs_listened = user_df[user_df['user_id'] == similar_user+1]['song_id'].unique()
        for song in songs_listened:
            if song not in recommended_songs:
                recommended_songs[song] = 1
            else:
                recommended_songs[song] += 1

    # Sort songs by frequency and return top N
    sorted_songs = sorted(recommended_songs.items(), key=lambda x: x[1], reverse=True)[:top_n]
    song_ids = [song_id for song_id, count in sorted_songs]
    recommended_songs_df = song_df[song_df['song_id'].isin(song_ids)]
    return recommended_songs_df

# Example Usage: Get recommendations for user 1
user_id = 1
recommendations = get_recommendations(user_id, user_profiles, song_df)

print(f"Recommended songs for user {user_id}:\n{recommendations}")