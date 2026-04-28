"""Voice mapping service — assigns ElevenLabs voices to characters based on detected gender."""

import os
import re
import requests
from typing import List, Dict, Optional

# Cache fetched voices during application lifetime
_cached_voices = None

# Fallback voices if API is unavailable (well-known ElevenLabs premade voice IDs)
FALLBACK_VOICES = [
    {'voice_id': 'pNInz6obpgDQGcFmaJgB', 'name': 'Adam', 'gender': 'male'},
    {'voice_id': 'ErXwobaYiN019PkySvjV', 'name': 'Antoni', 'gender': 'male'},
    {'voice_id': 'EXAVITQu4vr4xnSDxMaL', 'name': 'Bella', 'gender': 'female'},
    {'voice_id': 'MF3mGyEYCl7XYWbV9V6O', 'name': 'Elli', 'gender': 'female'},
    {'voice_id': 'TxGEqnHWrfWFTfGW9XjX', 'name': 'Josh', 'gender': 'male'},
    {'voice_id': 'VR6AewLTigWG4xSOukaG', 'name': 'Arnold', 'gender': 'male'},
    {'voice_id': 'pqHfZKP75CvOlQylNhV4', 'name': 'Bill', 'gender': 'male'},
    {'voice_id': 'nPczCjzI2devNBz1zQrb', 'name': 'Brian', 'gender': 'male'},
    {'voice_id': 'onwK4e9ZLuTAKqWW03F9', 'name': 'Daniel', 'gender': 'male'},
    {'voice_id': 'N2lVS1w4EtoT3dr4eOWO', 'name': 'Callum', 'gender': 'male'},
    {'voice_id': 'IKne3meq5aSn9XLyUdCD', 'name': 'Charlie', 'gender': 'male'},
    {'voice_id': 'XB0fDUnXU5powFXDhCwa', 'name': 'Charlotte', 'gender': 'female'},
    {'voice_id': 'iP95p4xoKVk53GoZ742B', 'name': 'Chris', 'gender': 'male'},
    {'voice_id': 'bIHbv24MWmeRgasZH58o', 'name': 'Will', 'gender': 'male'},
    {'voice_id': 'cgSgspJ2msm6clMCkdW9', 'name': 'Jessica', 'gender': 'female'},
]

# Default narrator voice
NARRATOR_VOICE = {'voice_id': 'pNInz6obpgDQGcFmaJgB', 'name': 'Adam', 'gender': 'male'}


def fetch_available_voices() -> List[Dict]:
    """
    Fetch available voices from ElevenLabs API and extract gender labels.
    """
    global _cached_voices

    if _cached_voices is not None:
        return _cached_voices

    api_key = os.environ.get('ELEVENLABS_API_KEY', '')

    if not api_key:
        print("WARNING: No ElevenLabs API key set. Using fallback voices.")
        _cached_voices = FALLBACK_VOICES
        return _cached_voices

    try:
        response = requests.get(
            'https://api.elevenlabs.io/v1/voices',
            headers={'xi-api-key': api_key},
            timeout=15
        )
        response.raise_for_status()

        data = response.json()
        voices = []
        for voice in data.get('voices', []):
            gender = voice.get('labels', {}).get('gender', 'neutral').lower()
            voices.append({
                'voice_id': voice['voice_id'],
                'name': voice.get('name', 'Unknown'),
                'gender': gender
            })

        # Debug: log voice gender breakdown
        male_count = sum(1 for v in voices if v['gender'] == 'male')
        female_count = sum(1 for v in voices if v['gender'] == 'female')
        other_count = len(voices) - male_count - female_count
        print(f"[VoiceMapper] Fetched {len(voices)} voices from API: {male_count} male, {female_count} female, {other_count} other")
        for v in voices:
            print(f"  -> {v['name']}: gender={v['gender']}")

        if voices:
            _cached_voices = voices
            return voices

    except Exception as e:
        print(f"WARNING: Could not fetch voices from ElevenLabs: {e}")

    _cached_voices = FALLBACK_VOICES
    return _cached_voices


def guess_character_gender(char_name: str, full_text: str) -> str:
    """Guess gender of a character based on nearby pronouns and name heuristics."""
    
    # ── Heuristic 1: Common name endings / known names ────────────────
    name_lower = char_name.lower().split()[-1]  # Use last/first name
    first_name = char_name.lower().split()[0]
    
    # Common female name patterns
    FEMALE_NAMES = {
        'aisha', 'priya', 'ananya', 'meera', 'neha', 'pooja', 'riya', 'sita', 'kavya',
        'mary', 'jane', 'elizabeth', 'emma', 'sarah', 'anna', 'maria', 'alice',
        'charlotte', 'jessica', 'emily', 'bella', 'sophia', 'olivia', 'lucy',
        'naina', 'isha', 'diya', 'zara', 'tara', 'sara', 'lara', 'kiara', 'ishita',
    }
    MALE_NAMES = {
        'rohan', 'arjun', 'vikram', 'rahul', 'amit', 'raj', 'karan', 'aditya',
        'john', 'james', 'robert', 'william', 'david', 'richard', 'thomas', 'charles',
        'michael', 'daniel', 'adam', 'josh', 'brian', 'chris', 'jake', 'mark',
        'aarav', 'vivaan', 'kabir', 'ishaan', 'dev', 'neil', 'ravi', 'suresh',
        'liam', 'noah', 'oliver', 'elijah', 'lucas', 'mason', 'ethan', 'alexander',
        'henry', 'jacob', 'benjamin', 'carter', 'owen', 'wyatt', 'matthew', 'jack',
        'luke', 'jayden', 'dylan', 'grayson', 'levi', 'isaac', 'gabriel', 'julian',
        'mateo', 'anthony', 'jaxon', 'lincoln', 'joshua', 'christopher', 'andrew',
        'theodore', 'caleb', 'ryan', 'asher', 'nathan', 'leo'
    }
    
    if first_name in FEMALE_NAMES:
        return 'female'
    if first_name in MALE_NAMES:
        return 'male'
    
    # Female name endings heuristic (works for many cultures)
    if first_name.endswith(('sha', 'tha', 'ika', 'ita', 'ini', 'ine', 'elle', 'ette', 'ina')):
        return 'female'
    
    # ── Heuristic 2: Pronoun analysis with narrow window ──────────────
    if not full_text:
        return 'neutral'
        
    male_score = 0
    female_score = 0
    
    MALE_PRONOUNS = {'he', 'him', 'his', 'himself'}
    FEMALE_PRONOUNS = {'she', 'her', 'hers', 'herself'}
    
    for match in re.finditer(rf'\b{re.escape(char_name)}\b', full_text, re.IGNORECASE):
        # Look in a narrow window BEFORE the name (100 chars)
        before_start = max(0, match.start() - 100)
        before_window = full_text[before_start:match.start()].lower()
        before_words = set(re.findall(r'\b\w+\b', before_window))
        
        # Look in a narrow window AFTER the name (100 chars)
        after_end = min(len(full_text), match.end() + 100)
        after_window = full_text[match.end():after_end].lower()
        after_words = set(re.findall(r'\b\w+\b', after_window))
        
        # Only count pronouns in the immediate vicinity
        # Pronouns AFTER the name are stronger signal (e.g. "Rohan, he said")
        male_score += sum(2 for w in after_words if w in MALE_PRONOUNS)
        male_score += sum(1 for w in before_words if w in MALE_PRONOUNS)
        female_score += sum(2 for w in after_words if w in FEMALE_PRONOUNS)
        female_score += sum(1 for w in before_words if w in FEMALE_PRONOUNS)
        
    if male_score > female_score and male_score > 0:
        return 'male'
    elif female_score > male_score and female_score > 0:
        return 'female'
        
    return 'neutral'


def assign_voices(characters: List[str], full_text: str = "") -> Dict[str, Dict]:
    """
    Assign unique ElevenLabs voices to characters based on contextual gender deduction.
    """
    voices = fetch_available_voices()

    voice_map = {}

    # Always assign narrator
    voice_map['Narrator'] = {
        'voice_id': NARRATOR_VOICE['voice_id'],
        'voice_name': NARRATOR_VOICE['name']
    }

    # Split voice pool
    available_male = [v for v in voices if v.get('gender') == 'male' and v['voice_id'] != NARRATOR_VOICE['voice_id']]
    available_female = [v for v in voices if v.get('gender') == 'female' and v['voice_id'] != NARRATOR_VOICE['voice_id']]
    
    print(f"[VoiceMapper] Male voice pool: {len(available_male)} voices")
    print(f"[VoiceMapper] Female voice pool: {len(available_female)} voices")
    
    # If API fails to load specific genders, fall back gracefully to the premade fallback voices
    if not available_male:
        available_male = [v for v in FALLBACK_VOICES if v['gender'] == 'male']
        print(f"[VoiceMapper] No male voices from API, using {len(available_male)} fallback male voices")
    if not available_female:
        available_female = [v for v in FALLBACK_VOICES if v['gender'] == 'female']
        print(f"[VoiceMapper] No female voices from API, using {len(available_female)} fallback female voices")

    male_idx = 0
    female_idx = 0

    for char_name in characters:
        if char_name == 'Narrator':
            continue

        pred_gender = guess_character_gender(char_name, full_text)
        
        if pred_gender == 'female' and available_female:
            voice = available_female[female_idx % len(available_female)]
            female_idx += 1
        else:
            voice = available_male[male_idx % len(available_male)]
            male_idx += 1

        print(f"[VoiceMapper] {char_name}: predicted={pred_gender} -> assigned={voice['name']} (gender={voice['gender']})")

        voice_map[char_name] = {
            'voice_id': voice['voice_id'],
            'voice_name': voice['name']
        }

    return voice_map

