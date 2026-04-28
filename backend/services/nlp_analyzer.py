"""NLP analysis service for character, dialogue, and emotion detection.

Uses pure regex and rule-based approaches for maximum compatibility.
No spaCy dependency required.
"""

import re
from typing import List, Dict, Set
from collections import Counter


# ─── Emotion Detection ───────────────────────────────────────────────

EMOTION_LEXICON = {
    'joy': [
        'happy', 'laughed', 'laugh', 'laughing', 'smiled', 'smile', 'smiling', 'grinned', 'grin',
        'delighted', 'cheerful', 'joyful', 'excited', 'thrilled', 'ecstatic', 'elated',
        'beaming', 'giggled', 'chuckled', 'rejoiced', 'celebrated', 'merry', 'jubilant',
        'wonderful', 'fantastic', 'amazing', 'brilliant', 'love', 'loved', 'adore', 'adored',
        'bliss', 'blissful', 'euphoria', 'euphoric', 'overjoyed', 'gleeful', 'radiant'
    ],
    'sadness': [
        'sad', 'cried', 'cry', 'crying', 'wept', 'weeping', 'tears', 'sobbed', 'sobbing',
        'mourned', 'mourning', 'grief', 'grieving', 'sorrow', 'sorrowful', 'melancholy',
        'depressed', 'heartbroken', 'devastated', 'miserable', 'gloomy', 'dejected',
        'forlorn', 'despondent', 'dismal', 'wretched', 'anguish', 'anguished', 'lonely',
        'lonesome', 'unhappy', 'tragic', 'tragedy', 'lost', 'hopeless', 'despair'
    ],
    'anger': [
        'angry', 'furious', 'rage', 'raged', 'raging', 'shouted', 'shout', 'shouting',
        'yelled', 'yell', 'yelling', 'screamed', 'scream', 'screaming', 'slammed',
        'punched', 'hit', 'struck', 'kicked', 'cursed', 'cursing', 'swore', 'furiously',
        'infuriated', 'enraged', 'livid', 'outraged', 'hostile', 'aggressive', 'violent',
        'wrath', 'fury', 'irritated', 'annoyed', 'frustrated', 'exasperated', 'seethed'
    ],
    'fear': [
        'afraid', 'scared', 'frightened', 'terrified', 'trembled', 'trembling', 'shaking',
        'shook', 'horror', 'horrified', 'panic', 'panicked', 'panicking', 'dread', 'dreaded',
        'anxious', 'nervous', 'worried', 'fearful', 'petrified', 'alarmed', 'startled',
        'shocked', 'gasped', 'gasp', 'froze', 'frozen', 'paralyzed', 'cowered', 'cowering',
        'flinched', 'flinching', 'terror', 'phobia', 'uneasy', 'apprehensive', 'tense'
    ],
    'surprise': [
        'surprised', 'astonished', 'amazed', 'stunned', 'bewildered', 'dumbfounded',
        'flabbergasted', 'astounded', 'incredulous', 'disbelief', 'unexpected', 'suddenly',
        'abruptly', 'jolted', 'staggered', 'speechless'
    ]
}


def detect_emotion(text: str) -> str:
    """
    Detect the dominant emotion in a text passage using keyword lexicon.
    
    Returns:
        Emotion label: 'joy', 'sadness', 'anger', 'fear', 'surprise', or 'neutral'.
    """
    text_lower = text.lower()
    words = set(re.findall(r'\b\w+\b', text_lower))

    scores = {}
    for emotion, keywords in EMOTION_LEXICON.items():
        score = sum(1 for kw in keywords if kw in words)
        scores[emotion] = score

    max_score = max(scores.values()) if scores else 0
    if max_score == 0:
        return 'neutral'

    return max(scores, key=scores.get)


# ─── Character Detection (Pure Regex) ────────────────────────────────

# Common English words that might match capitalized patterns but aren't names
STOP_WORDS = {
    'The', 'This', 'That', 'These', 'Those', 'Here', 'There', 'Where', 'When', 'What',
    'Which', 'Who', 'How', 'Why', 'All', 'Some', 'Any', 'Each', 'Every', 'Both', 'Few',
    'More', 'Most', 'Other', 'Such', 'Only', 'Just', 'Also', 'Very', 'Then', 'Now',
    'But', 'And', 'Yet', 'For', 'Nor', 'Not', 'His', 'Her', 'Its', 'Our', 'Your',
    'Their', 'She', 'His', 'Her', 'They', 'Them', 'Was', 'Were', 'Has', 'Have', 'Had',
    'May', 'Can', 'Will', 'Could', 'Would', 'Should', 'Must', 'Shall', 'Did', 'Does',
    'Yes', 'God', 'Lord', 'Sir', 'After', 'Before', 'During', 'Since', 'Until', 'While',
    'Once', 'About', 'Into', 'Over', 'Under', 'Between', 'Through', 'With', 'From',
    'Chapter', 'Part', 'Book', 'Act', 'Scene', 'Section', 'One', 'Two', 'Three', 'Four',
    'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'First', 'Second', 'Third', 'Last',
    'Next', 'Still', 'Even', 'Perhaps', 'Never', 'Always', 'Dear', 'Good', 'Great',
    'Little', 'Old', 'Young', 'Long', 'Much', 'Many', 'Well', 'Back', 'Down',
    'Away', 'Home', 'Father', 'Mother', 'Brother', 'Sister', 'Uncle', 'Aunt',
    'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday',
    'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August',
    'September', 'October', 'November', 'December', 'Nothing', 'Something', 'Everything',
    'Anything', 'Someone', 'Everyone', 'No', 'So', 'Too', 'If',
    # Common heading/section nouns that are not character names
    'Truth', 'Discovery', 'Goodbye', 'Meeting', 'End', 'Beginning', 'Return',
    'Arrival', 'Departure', 'Journey', 'Escape', 'Secret', 'Promise', 'Silence',
    'Storm', 'Night', 'Morning', 'Evening', 'Afternoon', 'Midnight', 'Dawn', 'Dusk',
    'Inside', 'Outside', 'Phone', 'Call', 'Letter', 'Rain', 'Light', 'Dark',
    'Prologue', 'Epilogue', 'Finale', 'Interlude', 'Introduction', 'Conclusion',
}

# Broad verbs for CHARACTER DETECTION (finding character names in text)
SPEECH_VERBS = (
    'said|asked|replied|whispered|shouted|exclaimed|muttered|murmured|cried|called|'
    'answered|demanded|insisted|suggested|explained|announced|declared|added|continued|'
    'began|started|finished|concluded|agreed|disagreed|argued|interrupted|warned|'
    'promised|threatened|begged|pleaded|gasped|sighed|groaned|moaned|laughed|'
    'snapped|growled|hissed|screamed|yelled|bellowed|'
    # Action/body-language verbs commonly used for character attribution
    'hesitated|admitted|smiled|nodded|shrugged|frowned|grinned|chuckled|giggled|'
    'paused|looked|glanced|stared|watched|turned|walked|ran|stood|sat|'
    'shook|waved|pointed|grabbed|held|pulled|pushed|leaned|knelt|rose|'
    'entered|left|arrived|approached|retreated|stepped|moved|rushed|hurried|'
    'noticed|realized|remembered|wondered|thought|felt|knew|understood|'
    'offered|accepted|refused|denied|confirmed|revealed|confessed|'
    'sobbed|wept|trembled|winced|blushed|paled|brightened|darkened'
)

# Narrow verbs for DIALOGUE SPEAKER ATTRIBUTION (only actual speech verbs)
# These indicate someone is SPEAKING, not just performing an action
ATTRIBUTION_VERBS = (
    'said|asked|replied|whispered|shouted|exclaimed|muttered|murmured|cried|called|'
    'answered|demanded|insisted|suggested|explained|announced|declared|added|continued|'
    'began|started|finished|concluded|agreed|disagreed|argued|interrupted|warned|'
    'promised|threatened|begged|pleaded|gasped|sighed|groaned|moaned|laughed|'
    'snapped|growled|hissed|screamed|yelled|bellowed|'
    'admitted|confirmed|confessed|revealed|hesitated|offered|refused|denied'
)


def detect_characters(text: str) -> List[str]:
    """
    Detect character names using regex patterns and dialogue attribution.
    
    Strategy:
    1. Find names from dialogue attribution ("said John", "Mary whispered")
    2. Find capitalized proper names in prose (heuristic)
    3. Consolidate and rank by frequency
    
    Returns:
        List of unique character names, ordered by frequency.
    """
    character_counts = Counter()

    # Strategy 1: Dialogue attribution (highest confidence)
    attribution_names = _extract_dialogue_attributions(text)
    for name in attribution_names:
        # Check each part of the name against stop words
        parts = name.split()
        if all(p not in STOP_WORDS for p in parts):
            character_counts[name] += 5

    # Strategy 2: Capitalized name patterns in prose (mid/after sentence)
    # Match names that appear mid-sentence (not at start of sentence)
    # Pattern: after lowercase word or comma/period+space, find capitalized word
    prose_pattern = re.compile(
        r'(?<=[a-z,;:]\s)([A-Z][a-z]{2,}(?:\s[A-Z][a-z]{2,})?)'
    )
    for match in prose_pattern.finditer(text):
        name = match.group(1).strip()
        parts = name.split()
        # Check each part against stop words
        if all(p not in STOP_WORDS for p in parts):
            character_counts[name] += 1

    # Strategy 3: Title + Name patterns (Mr., Mrs., Dr., etc.)
    title_pattern = re.compile(
        r'\b((?:Mr|Mrs|Ms|Miss|Dr|Prof|Professor|Sir|Lady|Lord|King|Queen|Prince|Princess|Captain|Colonel|General)'
        r'\.?\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\b'
    )
    for match in title_pattern.finditer(text):
        name = match.group(1).strip()
        character_counts[name] += 3

    # Consolidate similar names
    consolidated = _consolidate_names(character_counts)

    # Sort by frequency, filter low-frequency names
    sorted_chars = sorted(consolidated.items(), key=lambda x: x[1], reverse=True)
    characters = [name for name, count in sorted_chars if count >= 3]

    return characters[:20]


def _extract_dialogue_attributions(text: str) -> List[str]:
    """Extract character names from dialogue attribution patterns."""
    # Pattern: verb + Name (use [ \t]+ to avoid matching across newlines)
    pattern1 = re.compile(
        rf'(?:{SPEECH_VERBS})[ \t]+([A-Z][a-z]+(?:[ \t]+[A-Z][a-z]+)?)',
        re.MULTILINE
    )

    # Pattern: Name + verb (use [ \t]+ to avoid matching across newlines)
    pattern2 = re.compile(
        rf'([A-Z][a-z]+(?:[ \t]+[A-Z][a-z]+)?)[ \t]+(?:{SPEECH_VERBS})',
        re.MULTILINE
    )

    names = []
    for match in pattern1.finditer(text):
        names.append(match.group(1).strip())
    for match in pattern2.finditer(text):
        names.append(match.group(1).strip())

    return names


def _consolidate_names(name_counts: Counter) -> Counter:
    """Consolidate similar character names (e.g., 'Mr. Smith' and 'Smith')."""
    names = list(name_counts.keys())
    merged = Counter()
    used = set()

    # Sort by length (longest first) to prefer full names
    names.sort(key=len, reverse=True)

    for name in names:
        if name in used:
            continue

        canonical = name
        total = name_counts[name]

        for other in names:
            if other != name and other not in used:
                if other.lower() in name.lower() or name.lower() in other.lower():
                    total += name_counts[other]
                    used.add(other)

        merged[canonical] = total
        used.add(name)

    return merged


# ─── Dialogue Detection ──────────────────────────────────────────────

def detect_dialogues(text: str, characters: List[str]) -> List[Dict]:
    """
    Parse text into dialogue and narration segments.
    
    Uses adjacent narration context and turn-taking for speaker attribution.
    
    Returns:
        List of segments with 'type' ('dialogue'/'narration'), 'text', 'speaker'.
    """
    segments = []

    # Split by quoted speech (both " and " style quotes)
    quote_pattern = re.compile(r'(".*?"|".*?")', re.DOTALL)
    parts = quote_pattern.split(text)

    last_dialogue_speaker = None

    for idx, part in enumerate(parts):
        part_stripped = part.strip()
        if not part_stripped:
            continue

        is_quote = (part_stripped.startswith('"') and part_stripped.endswith('"')) or \
                   (part_stripped.startswith('\u201c') and part_stripped.endswith('\u201d'))

        if is_quote:
            clean_quote = part_stripped[1:-1].strip()
            if clean_quote:
                # Get ONLY the adjacent narration pieces (not the full text)
                prev_narration = parts[idx - 1] if idx > 0 else ''
                next_narration = parts[idx + 1] if idx < len(parts) - 1 else ''

                speaker = _find_speaker_in_context(
                    prev_narration, next_narration,
                    characters, text, last_dialogue_speaker
                )

                last_dialogue_speaker = speaker

                segments.append({
                    'type': 'dialogue',
                    'text': clean_quote,
                    'speaker': speaker
                })
        else:
            if part_stripped:
                segments.append({
                    'type': 'narration',
                    'text': part_stripped,
                    'speaker': 'Narrator'
                })

    if not segments:
        segments.append({
            'type': 'narration',
            'text': text,
            'speaker': 'Narrator'
        })

    return segments


def _find_speaker_in_context(
    prev_narration: str,
    next_narration: str,
    characters: List[str],
    full_text: str,
    last_speaker: str
) -> str:
    """
    Identify the speaker of a quote using only adjacent narration text.
    
    Strategies (in priority order):
    1. Explicit "Name + verb" in FIRST sentence of next_narration
    2. Pronoun + verb in FIRST sentence of next_narration  
    3. Continuation — if prev_narration starts with attribution for previous quote,
       the same speaker continues (e.g. '..." Arjun said. "...')
    4. Turn-taking (alternate between characters in conversation)
    5. Character name mentioned in adjacent narration
    """
    next_first = _first_sentence(next_narration)
    prev_first = _first_sentence(prev_narration)

    # Strategy 1: Explicit "Name + attribution_verb" in first sentence of next_narration
    # This catches: "Quote," Name said. / said Name.
    if next_first:
        for char_name in characters:
            patterns = [
                rf'\b{re.escape(char_name)}\b[ \t]+(?:{ATTRIBUTION_VERBS})\b',
                rf'\b(?:{ATTRIBUTION_VERBS})\b[ \t]+\b{re.escape(char_name)}\b',
            ]
            for pattern in patterns:
                if re.search(pattern, next_first, re.IGNORECASE):
                    return char_name

    # Strategy 2: Pronoun + attribution_verb in first sentence of next_narration
    # This catches: "Quote," she said. / he whispered.
    if next_first:
        female_pattern = re.compile(
            rf'\bshe\b[ \t]+(?:{ATTRIBUTION_VERBS})\b|\b(?:{ATTRIBUTION_VERBS})\b[ \t]+\bshe\b',
            re.IGNORECASE
        )
        male_pattern = re.compile(
            rf'\bhe\b[ \t]+(?:{ATTRIBUTION_VERBS})\b|\b(?:{ATTRIBUTION_VERBS})\b[ \t]+\bhe\b',
            re.IGNORECASE
        )

        if female_pattern.search(next_first):
            female_chars = _get_characters_by_gender(characters, full_text, 'female')
            if female_chars:
                return female_chars[0]

        if male_pattern.search(next_first):
            male_chars = _get_characters_by_gender(characters, full_text, 'male')
            if male_chars:
                return male_chars[0]

    # Strategy 3: Continuation — prev_narration starts with attribution for previous quote
    # Pattern: '"Quote1," Name said. "Quote2."' → both quotes are from Name
    # ONLY apply if prev_narration is essentially just the attribution tag
    # (no additional narration after it that might introduce a new speaker)
    if prev_first:
        remaining_after_first = prev_narration.strip()[len(prev_first.strip()):].strip()
        is_simple_attribution = len(remaining_after_first) < 10

        if is_simple_attribution:
            for char_name in characters:
                patterns = [
                    rf'\b{re.escape(char_name)}\b[ \t]+(?:{ATTRIBUTION_VERBS})\b',
                    rf'\b(?:{ATTRIBUTION_VERBS})\b[ \t]+\b{re.escape(char_name)}\b',
                ]
                for pattern in patterns:
                    if re.search(pattern, prev_first, re.IGNORECASE):
                        return char_name  # Same speaker continues

            # Pronoun continuation
            female_cont = re.compile(
                rf'\bshe\b[ \t]+(?:{ATTRIBUTION_VERBS})\b|\b(?:{ATTRIBUTION_VERBS})\b[ \t]+\bshe\b',
                re.IGNORECASE
            )
            male_cont = re.compile(
                rf'\bhe\b[ \t]+(?:{ATTRIBUTION_VERBS})\b|\b(?:{ATTRIBUTION_VERBS})\b[ \t]+\bhe\b',
                re.IGNORECASE
            )

            if female_cont.search(prev_first):
                female_chars = _get_characters_by_gender(characters, full_text, 'female')
                if female_chars:
                    return female_chars[0]

            if male_cont.search(prev_first):
                male_chars = _get_characters_by_gender(characters, full_text, 'male')
                if male_chars:
                    return male_chars[0]

    # Strategy 4: Turn-taking — if someone else spoke last, this is likely the other character
    if last_speaker and last_speaker != 'Narrator' and len(characters) >= 2:
        for char in characters:
            if char != last_speaker:
                return char

    # Strategy 5: Any character name mentioned in adjacent narration
    for narr in [next_narration, prev_narration]:
        if not narr:
            continue
        for char_name in characters:
            if re.search(rf'\b{re.escape(char_name)}\b', narr, re.IGNORECASE):
                return char_name

    return 'Narrator'


def _first_sentence(text: str) -> str:
    """Extract the first sentence from a text block."""
    if not text:
        return ''
    text = text.strip()
    # Split on sentence-ending punctuation followed by space or end
    match = re.match(r'^(.*?[.!?])(?:\s|$)', text, re.DOTALL)
    if match:
        return match.group(1)
    return text  # No sentence boundary found, return all


def _get_characters_by_gender(characters: List[str], full_text: str, gender: str) -> List[str]:
    """Filter characters by guessed gender based on pronouns and name heuristics."""
    from services.voice_mapper import guess_character_gender
    return [c for c in characters if guess_character_gender(c, full_text) == gender]


# ─── Combined Analysis ───────────────────────────────────────────────

def analyze_scene(scene_text: str, all_characters: List[str]) -> Dict:
    """
    Full NLP analysis on a scene.
    
    Returns:
        Dict with 'emotion', 'dialogues', 'scene_characters'.
    """
    emotion = detect_emotion(scene_text)
    dialogues = detect_dialogues(scene_text, all_characters)

    scene_chars = set()
    for seg in dialogues:
        if seg['speaker'] and seg['speaker'] != 'Narrator':
            scene_chars.add(seg['speaker'])

    text_lower = scene_text.lower()
    for char in all_characters:
        if char.lower() in text_lower:
            scene_chars.add(char)

    return {
        'emotion': emotion,
        'dialogues': dialogues,
        'scene_characters': list(scene_chars)
    }
