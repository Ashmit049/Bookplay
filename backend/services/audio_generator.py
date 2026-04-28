"""Audio generation service using ElevenLabs TTS API.

Enhanced with a deep emotion steering layer that uses:
1. Rich narrative 'previous_text' stage-directions per emotion
2. Aggressive style/stability knobs tuned per emotion
3. Emotion applied to BOTH dialogue and narration segments
"""

import os
import requests
import time
from typing import List, Dict, Optional

# ─── Per-Emotion Voice Settings ──────────────────────────────────────
# `style` is the primary emotion dial (0 = monotone, 1 = maximum expression)
# `stability` lower = more expressive variation between takes
EMOTION_SETTINGS = {
    'joy': {
        'stability': 0.30,
        'similarity_boost': 0.70,
        'style': 0.85,
        'use_speaker_boost': True,
        'speed': 1.05
    },
    'anger': {
        'stability': 0.25,
        'similarity_boost': 0.70,
        'style': 0.90,
        'use_speaker_boost': True,
        'speed': 1.10
    },
    'sadness': {
        'stability': 0.35,
        'similarity_boost': 0.70,
        'style': 0.80,
        'use_speaker_boost': True,
        'speed': 0.88
    },
    'fear': {
        'stability': 0.25,
        'similarity_boost': 0.70,
        'style': 0.85,
        'use_speaker_boost': True,
        'speed': 1.12
    },
    'surprise': {
        'stability': 0.28,
        'similarity_boost': 0.70,
        'style': 0.80,
        'use_speaker_boost': True,
        'speed': 1.08
    },
    'neutral': {
        'stability': 0.50,
        'similarity_boost': 0.75,
        'style': 0.15,
        'use_speaker_boost': True,
        'speed': 1.00
    }
}

# ─── Rich Emotion Stage-Directions ───────────────────────────────────
# These are fed as `previous_text` to the ElevenLabs model.
# The model has never "spoken" this text, but it uses it as emotional
# context — like an actor reading a stage direction before delivering
# a line.  The richer and more specific the cue, the more the model
# inflects its delivery.

EMOTION_STAGE_DIRECTIONS = {
    'joy': {
        'dialogue': (
            "The character broke into a wide grin, eyes sparkling with pure "
            "delight. Their voice was warm, bright, and bubbling with happiness. "
            "They spoke with infectious enthusiasm and a smile in every word:"
        ),
        'narration': (
            "The narrator's tone became warm and uplifting, painting the scene "
            "with a sense of wonder and happiness. There was lightness and "
            "gentle joy in every sentence:"
        )
    },
    'sadness': {
        'dialogue': (
            "The character's voice broke slightly, heavy with grief. Their words "
            "came slowly, each one weighed down by sorrow. They fought back "
            "tears, speaking in a quiet, trembling, heartbroken whisper:"
        ),
        'narration': (
            "The narrator's voice dropped to a hushed, mournful tone. Each "
            "word carried the weight of loss and melancholy. The pace slowed, "
            "as if the story itself was reluctant to continue:"
        )
    },
    'anger': {
        'dialogue': (
            "The character's jaw clenched. Their voice rose sharp and cutting, "
            "trembling with barely contained fury. Each word was spat out with "
            "raw intensity, aggressive and confrontational:"
        ),
        'narration': (
            "The narrator's voice grew hard and tense, charged with conflict "
            "and rising hostility. The sentences hit like punches, each one "
            "delivered with clipped, forceful urgency:"
        )
    },
    'fear': {
        'dialogue': (
            "The character's breath quickened. Their voice shook with terror, "
            "barely above a frightened whisper. Every word was rushed and "
            "unsteady, as though something dreadful was closing in:"
        ),
        'narration': (
            "The narrator's voice became tight and anxious, dripping with dread. "
            "Each sentence was laced with suspense, spoken in a hushed, "
            "urgent tone as if danger lurked just out of sight:"
        )
    },
    'surprise': {
        'dialogue': (
            "The character gasped, eyes wide with shock. Their voice shot up "
            "in pitch, words tumbling out in breathless astonishment. They "
            "could barely believe what they were saying:"
        ),
        'narration': (
            "The narrator's voice lifted suddenly with wide-eyed amazement, "
            "the rhythm breaking as something unexpected unfolded. The tone "
            "was charged with disbelief and wonder:"
        )
    },
    'neutral': {
        'dialogue': '',
        'narration': ''
    }
}


def generate_scene_audio(
    scene_segments: List[Dict],
    voice_map: Dict[str, Dict],
    emotion: str,
    output_path: str
) -> Optional[str]:
    """
    Generate audio for a single scene by processing each segment.

    Segments are dialogue or narration pieces. Each segment uses the
    voice of the assigned speaker.

    Args:
        scene_segments: List of {'type': str, 'text': str, 'speaker': str}
        voice_map: Mapping of character name → {'voice_id', 'voice_name'}
        emotion: Scene emotion label
        output_path: Path to save the final audio file

    Returns:
        Output path if successful, None if failed.
    """
    api_key = os.environ.get('ELEVENLABS_API_KEY', '')

    if not api_key:
        raise ValueError("ELEVENLABS_API_KEY environment variable is not set")

    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    audio_chunks = []
    settings = EMOTION_SETTINGS.get(emotion, EMOTION_SETTINGS['neutral'])
    stage_dirs = EMOTION_STAGE_DIRECTIONS.get(emotion, EMOTION_STAGE_DIRECTIONS['neutral'])

    # Build a case-insensitive lookup so "emma" and "Emma" resolve the same voice
    voice_map_lower = {k.lower().strip(): v for k, v in voice_map.items()}

    for segment in scene_segments:
        text = segment['text'].strip()
        if not text or len(text) < 2:
            continue

        speaker = segment.get('speaker', 'Narrator').strip()
        seg_type = segment.get('type', 'narration')

        # Try exact match first, then case-insensitive, then fallback to Narrator
        voice_info = (
            voice_map.get(speaker)
            or voice_map_lower.get(speaker.lower())
            or voice_map.get('Narrator')
        )

        if not voice_info:
            voice_info = list(voice_map.values())[0]

        voice_id = voice_info['voice_id']

        # Select the appropriate stage direction for this segment type
        context_prompt = stage_dirs.get(seg_type, stage_dirs.get('narration', ''))

        # Generate TTS
        chunk = _call_elevenlabs_tts(
            api_key, voice_id, text, settings,
            previous_text=context_prompt
        )
        if chunk:
            audio_chunks.append(chunk)

        # Small delay to avoid rate limiting
        time.sleep(0.2)

    if not audio_chunks:
        return None

    # Concatenate all audio chunks
    combined = b''.join(audio_chunks)

    with open(output_path, 'wb') as f:
        f.write(combined)

    return output_path


def _call_elevenlabs_tts(
    api_key: str,
    voice_id: str,
    text: str,
    settings: Dict,
    previous_text: str = "",
    max_retries: int = 3
) -> Optional[bytes]:
    """
    Call ElevenLabs TTS API for a single text segment.

    Args:
        api_key: ElevenLabs API key
        voice_id: Voice ID to use
        text: Text to synthesize
        settings: Voice settings dict
        previous_text: Emotional context fed before the spoken text
        max_retries: Max retry attempts on failure

    Returns:
        Audio bytes (MP3) or None on failure
    """
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"

    headers = {
        'xi-api-key': api_key,
        'Content-Type': 'application/json',
        'Accept': 'audio/mpeg'
    }

    # Truncate very long text (ElevenLabs has a limit)
    if len(text) > 5000:
        text = text[:5000]

    payload = {
        'text': text,
        'model_id': 'eleven_multilingual_v2',
        'voice_settings': {
            'stability': settings.get('stability', 0.5),
            'similarity_boost': settings.get('similarity_boost', 0.75),
            'style': settings.get('style', 0.0),
            'use_speaker_boost': settings.get('use_speaker_boost', True)
        }
    }

    if previous_text:
        payload['previous_text'] = previous_text

    for attempt in range(max_retries):
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=60)

            if response.status_code == 200:
                return response.content

            if response.status_code == 429:
                # Rate limited — wait and retry
                wait_time = (attempt + 1) * 5
                print(f"Rate limited. Waiting {wait_time}s before retry...")
                time.sleep(wait_time)
                continue

            print(f"ElevenLabs API error {response.status_code}: {response.text[:200]}")

            if response.status_code >= 500:
                time.sleep(2)
                continue

            return None

        except requests.exceptions.Timeout:
            print(f"Request timeout (attempt {attempt + 1}/{max_retries})")
            time.sleep(2)
            continue
        except requests.exceptions.RequestException as e:
            print(f"Request error: {e}")
            return None

    print(f"Failed to generate audio after {max_retries} attempts")
    return None
