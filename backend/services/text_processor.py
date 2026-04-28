"""Text cleaning and scene splitting service."""

import re
from typing import List


def clean_text(text: str) -> str:
    """
    Clean and normalize raw text for processing.
    
    Args:
        text: Raw input text.
        
    Returns:
        Cleaned text ready for NLP processing.
    """
    # Fix encoding issues
    text = text.encode('utf-8', errors='ignore').decode('utf-8')

    # Remove null bytes
    text = text.replace('\x00', '')

    # Normalize unicode quotes to ASCII
    text = text.replace('\u201c', '"').replace('\u201d', '"')
    text = text.replace('\u2018', "'").replace('\u2019', "'")
    text = text.replace('\u2014', '—').replace('\u2013', '–')

    # Normalize whitespace
    text = re.sub(r'\t', '    ', text)
    text = re.sub(r' {2,}', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)

    # Remove strange control characters
    text = re.sub(r'[\x01-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)

    return text.strip()


def split_into_scenes(text: str, max_scene_length: int = 3000, min_scene_length: int = 200) -> List[str]:
    """
    Split text into meaningful scenes using multiple strategies.
    
    Strategy priority:
    1. Chapter headings (Chapter 1, CHAPTER I, etc.)
    2. Scene break markers (***, ---, ###, ~~~)
    3. Large paragraph gaps
    4. Fallback: split by paragraph groups
    
    Args:
        text: Cleaned text to split.
        max_scene_length: Maximum characters per scene.
        min_scene_length: Minimum characters per scene (smaller scenes get merged).
        
    Returns:
        List of scene text strings.
    """
    # Strategy 1: Try chapter headings
    scenes = _split_by_chapters(text)
    if len(scenes) > 1:
        scenes = _enforce_scene_limits(scenes, max_scene_length, min_scene_length)
        return scenes

    # Strategy 2: Try scene break markers
    scenes = _split_by_markers(text)
    if len(scenes) > 1:
        scenes = _enforce_scene_limits(scenes, max_scene_length, min_scene_length)
        return scenes

    # Strategy 3: Split by paragraph groups
    scenes = _split_by_paragraphs(text, max_scene_length, min_scene_length)
    return scenes


def _split_by_chapters(text: str) -> List[str]:
    """Split text by chapter headings."""
    # Match patterns like "Chapter 1", "CHAPTER ONE", "Chapter I", "PART 1", etc.
    chapter_pattern = re.compile(
        r'\n\s*(?:chapter|part|book|act|section|scene)\s+(?:\d+|[ivxlcdm]+|one|two|three|four|five|six|seven|eight|nine|ten'
        r'|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty)[^\n]*',
        re.IGNORECASE
    )

    # Also match emoji scene markers like "🎬 Scene 2: Title"
    emoji_scene_pattern = re.compile(
        r'\n\s*(?:🎬|🎭|📖|📕|📗|📘)\s*(?:scene|chapter|part|act)?\s*\d*[^\n]*',
        re.IGNORECASE
    )

    # Try emoji markers first
    parts = emoji_scene_pattern.split(text)
    if len(parts) > 1:
        scenes = [p.strip() for p in parts if p.strip()]
        return scenes

    parts = chapter_pattern.split(text)

    # Filter out empty parts
    scenes = [p.strip() for p in parts if p.strip()]
    return scenes


def _split_by_markers(text: str) -> List[str]:
    """Split text by scene break markers."""
    # Match common scene break patterns
    marker_pattern = re.compile(r'\n\s*(?:\*\s*\*\s*\*|---+|###|~~~|• • •|◆ ◆ ◆|={3,})\s*\n')

    parts = marker_pattern.split(text)
    scenes = [p.strip() for p in parts if p.strip()]
    return scenes


def _split_by_paragraphs(text: str, max_length: int, min_length: int) -> List[str]:
    """Split text into scenes by grouping paragraphs."""
    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]

    if not paragraphs:
        return [text]

    scenes = []
    current_scene = []
    current_length = 0

    for para in paragraphs:
        para_len = len(para)

        # If adding this paragraph would exceed max length, start new scene
        if current_length + para_len > max_length and current_length >= min_length:
            scenes.append('\n\n'.join(current_scene))
            current_scene = [para]
            current_length = para_len
        else:
            current_scene.append(para)
            current_length += para_len

    # Add the last scene
    if current_scene:
        scenes.append('\n\n'.join(current_scene))

    return scenes if scenes else [text]


def _enforce_scene_limits(scenes: List[str], max_length: int, min_length: int) -> List[str]:
    """Merge small scenes and split large ones."""
    result = []

    for scene in scenes:
        if len(scene) < min_length and result:
            # Merge with previous scene
            result[-1] = result[-1] + '\n\n' + scene
        elif len(scene) > max_length:
            # Split large scene by paragraphs
            sub_scenes = _split_by_paragraphs(scene, max_length, min_length)
            result.extend(sub_scenes)
        else:
            result.append(scene)

    return result if result else scenes
