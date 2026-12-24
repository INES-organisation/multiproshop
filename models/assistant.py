"""Conversations de l'assistant client (chat du site et des boutiques), gardées pour l'admin.

Une conversation appartient à un site : « multiproshop » ou le code d'une boutique (serenis…).
Le navigateur ne garde que le jeton ; l'historique envoyé à Claude est relu ici, jamais repris du client.
"""
import json
import secrets
from datetime import datetime

from extensions import db


class AssistantConversation(db.Model):
    __tablename__ = 'assistant_conversation'

    id = db.Column(db.Integer, primary_key=True)
    token = db.Column(db.String(40), unique=True, nullable=False, default=lambda: secrets.token_urlsafe(24))
    site = db.Column(db.String(30), nullable=False, default='multiproshop', index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    email = db.Column(db.String(120), nullable=True)  # donné dans le chat ou compte connecté
    page = db.Column(db.String(300), nullable=True)  # page d'où le client a écrit en premier
    ip = db.Column(db.String(64), nullable=True)
    handoff_at = db.Column(db.DateTime, nullable=True)  # transmise à l'équipe (réclamation, demande d'un humain…)
    handoff_reason = db.Column(db.String(300), nullable=True)
    resolved_at = db.Column(db.DateTime, nullable=True)  # traitée dans l'admin
    message_count = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    messages = db.relationship('AssistantMessage', backref='conversation', lazy='dynamic',
                               cascade='all, delete-orphan', order_by='AssistantMessage.id')


class AssistantMessage(db.Model):
    __tablename__ = 'assistant_message'

    id = db.Column(db.Integer, primary_key=True)
    conversation_id = db.Column(db.Integer, db.ForeignKey('assistant_conversation.id'), nullable=False, index=True)
    role = db.Column(db.String(10), nullable=False)  # user, assistant
    content = db.Column(db.Text, nullable=False)
    products = db.Column(db.Text, nullable=True)  # JSON [id, …] montrés en cartes sous la réponse
    fallback = db.Column(db.Boolean, default=False)  # réponse de secours (INES ou Claude indisponible)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def product_ids(self):
        try:
            return [int(i) for i in json.loads(self.products or '[]')]
        except (ValueError, TypeError):
            return []
