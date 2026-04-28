"""BookPlay — API routes for book upload, processing, and retrieval."""

import os
import threading
import uuid
from flask import Blueprint, request, jsonify, current_app, send_file
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models import db, Book, Scene, Character, scene_characters

api_bp = Blueprint('api', __name__, url_prefix='/api')

ALLOWED_EXTENSIONS = {'pdf', 'txt'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# ─── Book Listing ────────────────────────────────────────────────────

@api_bp.route('/books', methods=['GET'])
@login_required
def get_books():
    """Get all books for the current user."""
    books = Book.query.filter_by(user_id=current_user.id).order_by(Book.upload_date.desc()).all()
    return jsonify({'books': [b.to_dict() for b in books]})


@api_bp.route('/books/<int:book_id>', methods=['GET'])
@login_required
def get_book(book_id):
    """Get a single book with scenes and characters."""
    book = Book.query.filter_by(id=book_id, user_id=current_user.id).first()
    if not book:
        return jsonify({'error': 'Book not found'}), 404

    data = book.to_dict(include_text=True)
    data['scenes'] = [s.to_dict() for s in book.scenes]
    data['characters'] = [c.to_dict() for c in book.characters]

    return jsonify({'book': data})


@api_bp.route('/books/<int:book_id>/status', methods=['GET'])
@login_required
def get_book_status(book_id):
    """Check processing status of a book."""
    book = Book.query.filter_by(id=book_id, user_id=current_user.id).first()
    if not book:
        return jsonify({'error': 'Book not found'}), 404

    return jsonify({
        'status': book.status,
        'processing_step': book.processing_step,
        'error_message': book.error_message,
        'scene_count': len(book.scenes),
        'character_count': len(book.characters)
    })


# ─── Download Full Audiobook ─────────────────────────────────────────

@api_bp.route('/books/<int:book_id>/download', methods=['GET'])
@login_required
def download_book(book_id):
    """Download the full audiobook as a single MP3 file."""
    import tempfile

    book = Book.query.filter_by(id=book_id, user_id=current_user.id).first()
    if not book:
        return jsonify({'error': 'Book not found'}), 404

    if book.status != 'completed':
        return jsonify({'error': 'Book is not ready for download'}), 400

    audio_folder = current_app.config['AUDIO_FOLDER']

    # Collect all scene audio files in order
    audio_paths = []
    for scene in book.scenes:
        if scene.audio_path:
            full_path = os.path.join(audio_folder, scene.audio_path)
            if os.path.exists(full_path):
                audio_paths.append(full_path)

    if not audio_paths:
        return jsonify({'error': 'No audio files found'}), 404

    # If only one scene, send it directly
    if len(audio_paths) == 1:
        safe_title = "".join(c for c in book.title if c.isalnum() or c in ' _-').strip()
        return send_file(
            audio_paths[0],
            mimetype='audio/mpeg',
            as_attachment=True,
            download_name=f"{safe_title}.mp3"
        )

    # Concatenate all MP3 files into one
    combined_path = os.path.join(
        tempfile.gettempdir(),
        f"bookplay_{book_id}_{uuid.uuid4().hex[:8]}.mp3"
    )

    with open(combined_path, 'wb') as outfile:
        for path in audio_paths:
            with open(path, 'rb') as infile:
                outfile.write(infile.read())

    safe_title = "".join(c for c in book.title if c.isalnum() or c in ' _-').strip()
    return send_file(
        combined_path,
        mimetype='audio/mpeg',
        as_attachment=True,
        download_name=f"{safe_title}.mp3"
    )


@api_bp.route('/books/upload', methods=['POST'])
@login_required
def upload_book():
    """Upload a new book (text or PDF) and start processing."""
    title = request.form.get('title', '').strip()

    if not title:
        return jsonify({'error': 'Book title is required'}), 400

    raw_text = None
    original_filename = None

    # Check for file upload
    if 'file' in request.files:
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        if not allowed_file(file.filename):
            return jsonify({'error': 'Only PDF and TXT files are allowed'}), 400

        original_filename = secure_filename(file.filename)
        ext = original_filename.rsplit('.', 1)[1].lower()

        # Save uploaded file
        upload_dir = current_app.config['UPLOAD_FOLDER']
        unique_name = f"{uuid.uuid4().hex}_{original_filename}"
        file_path = os.path.join(upload_dir, unique_name)
        file.save(file_path)

        if ext == 'pdf':
            # Extract text from PDF
            try:
                from services.pdf_extractor import extract_text_from_pdf
                raw_text = extract_text_from_pdf(file_path)
            except ValueError as e:
                os.remove(file_path)
                return jsonify({'error': str(e)}), 400
            except Exception as e:
                os.remove(file_path)
                return jsonify({'error': f'Failed to extract PDF text: {str(e)}'}), 500
        else:
            # Read text file
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    raw_text = f.read()
            except Exception as e:
                os.remove(file_path)
                return jsonify({'error': f'Failed to read text file: {str(e)}'}), 500

    elif request.form.get('text', '').strip():
        raw_text = request.form.get('text', '').strip()
        original_filename = 'pasted_text.txt'
    else:
        return jsonify({'error': 'Please upload a file or provide text'}), 400

    if not raw_text or len(raw_text.strip()) < 50:
        return jsonify({'error': 'Text content is too short. Please provide at least 50 characters.'}), 400

    # Create book record
    book = Book(
        user_id=current_user.id,
        title=title,
        original_filename=original_filename,
        raw_text=raw_text,
        status='processing',
        processing_step='Initializing...'
    )
    db.session.add(book)
    db.session.commit()

    book_id = book.id

    # Start background processing
    app = current_app._get_current_object()
    thread = threading.Thread(target=_process_book, args=(app, book_id))
    thread.daemon = True
    thread.start()

    return jsonify({
        'message': 'Book uploaded successfully. Processing started.',
        'book': book.to_dict()
    }), 201


# ─── Book Deletion ───────────────────────────────────────────────────

@api_bp.route('/books/<int:book_id>', methods=['DELETE'])
@login_required
def delete_book(book_id):
    """Delete a book and all associated data."""
    book = Book.query.filter_by(id=book_id, user_id=current_user.id).first()
    if not book:
        return jsonify({'error': 'Book not found'}), 404

    # Delete audio files
    audio_dir = os.path.join(current_app.config['AUDIO_FOLDER'], str(book_id))
    if os.path.exists(audio_dir):
        import shutil
        shutil.rmtree(audio_dir, ignore_errors=True)

    db.session.delete(book)
    db.session.commit()

    return jsonify({'message': 'Book deleted successfully'})


# ─── Regenerate Audio ────────────────────────────────────────────────

@api_bp.route('/books/<int:book_id>/regenerate', methods=['POST'])
@login_required
def regenerate_book(book_id):
    """Re-process and regenerate audio for a book."""
    book = Book.query.filter_by(id=book_id, user_id=current_user.id).first()
    if not book:
        return jsonify({'error': 'Book not found'}), 404

    if book.status == 'processing':
        return jsonify({'error': 'Book is already being processed'}), 409

    # Clear existing scenes and characters safely via ORM to clear association tables
    for scene in Scene.query.filter_by(book_id=book_id).all():
        db.session.delete(scene)
    for char in Character.query.filter_by(book_id=book_id).all():
        db.session.delete(char)
    
    db.session.commit()

    # Delete existing audio
    audio_dir = os.path.join(current_app.config['AUDIO_FOLDER'], str(book_id))
    if os.path.exists(audio_dir):
        import shutil
        shutil.rmtree(audio_dir, ignore_errors=True)

    # Update status
    book.status = 'processing'
    book.processing_step = 'Initializing re-processing...'
    book.error_message = None
    db.session.commit()

    # Start background processing
    app = current_app._get_current_object()
    thread = threading.Thread(target=_process_book, args=(app, book_id))
    thread.daemon = True
    thread.start()

    return jsonify({'message': 'Regeneration started', 'book': book.to_dict()})


# ─── User Statistics ─────────────────────────────────────────────────

@api_bp.route('/stats', methods=['GET'])
@login_required
def get_stats():
    """Get aggregated statistics for the current user."""
    from datetime import datetime, timedelta
    from sqlalchemy import func

    user_id = current_user.id

    # Book counts by status
    books = Book.query.filter_by(user_id=user_id).all()
    total_books = len(books)
    completed_books = sum(1 for b in books if b.status == 'completed')
    processing_books = sum(1 for b in books if b.status == 'processing')
    failed_books = sum(1 for b in books if b.status == 'failed')

    # Scene & character counts + listening time
    total_scenes = 0
    total_characters = 0
    total_duration = 0.0
    emotion_counts = {}

    for book in books:
        total_characters += len(book.characters)
        for scene in book.scenes:
            total_scenes += 1
            if scene.duration:
                total_duration += scene.duration
            emotion = scene.emotion or 'neutral'
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1

    # Books per month (last 6 months)
    now = datetime.utcnow()
    months_data = []
    for i in range(5, -1, -1):
        # Calculate month start/end
        month_date = now - timedelta(days=i * 30)
        month_start = month_date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if month_start.month == 12:
            month_end = month_start.replace(year=month_start.year + 1, month=1)
        else:
            month_end = month_start.replace(month=month_start.month + 1)

        count = Book.query.filter(
            Book.user_id == user_id,
            Book.upload_date >= month_start,
            Book.upload_date < month_end
        ).count()

        months_data.append({
            'month': month_start.strftime('%b'),
            'year': month_start.year,
            'count': count
        })

    # Recent books (last 5)
    recent_books = Book.query.filter_by(user_id=user_id) \
        .order_by(Book.upload_date.desc()).limit(5).all()

    return jsonify({
        'stats': {
            'total_books': total_books,
            'completed_books': completed_books,
            'processing_books': processing_books,
            'failed_books': failed_books,
            'total_scenes': total_scenes,
            'total_characters': total_characters,
            'total_duration': round(total_duration, 1),
            'emotion_distribution': emotion_counts,
            'books_per_month': months_data,
            'recent_books': [b.to_dict() for b in recent_books],
            'member_since': current_user.created_at.isoformat()
        }
    })


# ─── Background Processing Pipeline ─────────────────────────────────

def _process_book(app, book_id):
    """
    Full processing pipeline running in a background thread.
    
    Steps:
    1. Clean text
    2. Split into scenes
    3. Detect characters
    4. Analyze each scene (dialogues, emotions)
    5. Assign voices
    6. Generate audio for each scene
    """
    with app.app_context():
        book = Book.query.get(book_id)
        if not book:
            return

        try:
            # ── Step 1: Clean text ────────────────────────────────
            _update_step(book, 'Cleaning and preprocessing text...')
            from services.text_processor import clean_text, split_into_scenes
            cleaned = clean_text(book.raw_text)

            # ── Step 2: Split into scenes ─────────────────────────
            _update_step(book, 'Splitting text into scenes...')
            scene_texts = split_into_scenes(cleaned)

            # ── Step 3: Detect characters ─────────────────────────
            _update_step(book, 'Detecting characters...')
            from services.nlp_analyzer import detect_characters, analyze_scene
            all_characters = detect_characters(cleaned)

            # ── Step 4: Assign voices ─────────────────────────────
            _update_step(book, 'Assigning voices to characters...')
            from services.voice_mapper import assign_voices
            voice_map = assign_voices(all_characters, cleaned)

            # Save characters to database
            char_models = {}
            # Always add narrator
            narrator = Character(book_id=book.id, name='Narrator',
                                 voice_id=voice_map['Narrator']['voice_id'],
                                 voice_name=voice_map['Narrator']['voice_name'])
            db.session.add(narrator)
            char_models['Narrator'] = narrator

            for char_name in all_characters:
                if char_name in voice_map:
                    c = Character(book_id=book.id, name=char_name,
                                  voice_id=voice_map[char_name]['voice_id'],
                                  voice_name=voice_map[char_name]['voice_name'])
                    db.session.add(c)
                    char_models[char_name] = c

            db.session.flush()  # Get IDs

            # ── Step 5: Analyze scenes and generate audio ─────────
            from services.audio_generator import generate_scene_audio
            audio_dir = os.path.join(app.config['AUDIO_FOLDER'], str(book.id))
            os.makedirs(audio_dir, exist_ok=True)

            total_scenes = len(scene_texts)
            for i, scene_text in enumerate(scene_texts):
                scene_num = i + 1
                _update_step(book, f'Processing scene {scene_num}/{total_scenes}...')

                # Analyze scene
                analysis = analyze_scene(scene_text, all_characters)

                # Debug: log dialogue attributions
                print(f"\n[DialogueDebug] Scene {scene_num} — {len(analysis['dialogues'])} segments:")
                for seg in analysis['dialogues']:
                    preview = seg['text'][:60].replace('\n', ' ')
                    print(f"  [{seg['type']}] {seg['speaker']}: \"{preview}...\"" if len(seg['text']) > 60 else f"  [{seg['type']}] {seg['speaker']}: \"{preview}\"")

                # Create scene record
                audio_filename = f"scene_{scene_num}_{uuid.uuid4().hex[:8]}.mp3"
                audio_path = os.path.join(audio_dir, audio_filename)

                scene = Scene(
                    book_id=book.id,
                    scene_number=scene_num,
                    text=scene_text,
                    emotion=analysis['emotion']
                )
                db.session.add(scene)
                db.session.flush()

                # Link characters to scene
                for char_name in analysis['scene_characters']:
                    if char_name in char_models:
                        scene.characters.append(char_models[char_name])

                # Generate audio
                _update_step(book, f'Generating audio for scene {scene_num}/{total_scenes}...')
                try:
                    result = generate_scene_audio(
                        scene_segments=analysis['dialogues'],
                        voice_map=voice_map,
                        emotion=analysis['emotion'],
                        output_path=audio_path
                    )
                    if result:
                        scene.audio_path = f"{book.id}/{audio_filename}"
                        scene.duration = _get_mp3_duration(audio_path)
                except Exception as e:
                    print(f"Audio generation failed for scene {scene_num}: {e}")
                    # Continue processing — scene will just not have audio

                db.session.commit()

            # ── Done ──────────────────────────────────────────────
            book.status = 'completed'
            book.processing_step = 'Complete'
            book.error_message = None
            db.session.commit()
            print(f"Book '{book.title}' processing completed. {total_scenes} scenes.")

        except Exception as e:
            import traceback
            traceback.print_exc()
            book.status = 'failed'
            book.error_message = str(e)
            book.processing_step = 'Failed'
            db.session.commit()
            print(f"Book processing failed: {e}")


def _update_step(book, step):
    """Update the processing step for a book."""
    book.processing_step = step
    db.session.commit()


def _get_mp3_duration(filepath):
    """Get duration of an MP3 file in seconds."""
    try:
        from mutagen.mp3 import MP3
        with open(filepath, 'rb') as f:
            audio = MP3(f)
            return round(audio.info.length, 1)
    except Exception:
        pass

    # Fallback: estimate from file size (128kbps average)
    try:
        file_size = os.path.getsize(filepath)
        # 128 kbps = 16000 bytes per second
        return round(file_size / 16000, 1)
    except Exception:
        return 0.0


def backfill_durations(app):
    """Backfill duration for existing scenes that have audio but no duration."""
    with app.app_context():
        scenes = Scene.query.filter(
            Scene.audio_path.isnot(None),
            (Scene.duration.is_(None)) | (Scene.duration == 0)
        ).all()

        if not scenes:
            return

        audio_folder = app.config['AUDIO_FOLDER']
        updated = 0
        for scene in scenes:
            filepath = os.path.join(audio_folder, scene.audio_path)
            if os.path.exists(filepath):
                scene.duration = _get_mp3_duration(filepath)
                updated += 1

        db.session.commit()
        if updated:
            print(f"Backfilled duration for {updated} scenes.")

