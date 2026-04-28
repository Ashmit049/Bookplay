from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

# Junction table for scenes ↔ characters
scene_characters = db.Table(
    'scene_characters',
    db.Column('scene_id', db.Integer, db.ForeignKey('scenes.id'), primary_key=True),
    db.Column('character_id', db.Integer, db.ForeignKey('characters.id'), primary_key=True)
)


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    books = db.relationship('Book', backref='user', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat()
        }


class Book(db.Model):
    __tablename__ = 'books'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    original_filename = db.Column(db.String(200))
    raw_text = db.Column(db.Text)
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='uploaded')  # uploaded, processing, completed, failed
    error_message = db.Column(db.Text)
    processing_step = db.Column(db.String(100))  # Current processing step description

    scenes = db.relationship('Scene', backref='book', lazy=True, cascade='all, delete-orphan',
                             order_by='Scene.scene_number')
    characters = db.relationship('Character', backref='book', lazy=True, cascade='all, delete-orphan')

    def to_dict(self, include_text=False):
        data = {
            'id': self.id,
            'title': self.title,
            'original_filename': self.original_filename,
            'upload_date': self.upload_date.isoformat(),
            'status': self.status,
            'error_message': self.error_message,
            'processing_step': self.processing_step,
            'scene_count': len(self.scenes),
            'character_count': len(self.characters)
        }
        if include_text:
            data['raw_text'] = self.raw_text
        return data


class Scene(db.Model):
    __tablename__ = 'scenes'

    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    scene_number = db.Column(db.Integer, nullable=False)
    text = db.Column(db.Text, nullable=False)
    emotion = db.Column(db.String(50), default='neutral')
    audio_path = db.Column(db.String(500))
    duration = db.Column(db.Float)

    characters = db.relationship('Character', secondary=scene_characters, backref='scenes')

    def to_dict(self):
        return {
            'id': self.id,
            'scene_number': self.scene_number,
            'text': self.text,
            'emotion': self.emotion,
            'audio_path': self.audio_path,
            'duration': self.duration,
            'characters': [c.to_dict() for c in self.characters]
        }


class Character(db.Model):
    __tablename__ = 'characters'

    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    voice_id = db.Column(db.String(100))
    voice_name = db.Column(db.String(100))

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'voice_id': self.voice_id,
            'voice_name': self.voice_name
        }
