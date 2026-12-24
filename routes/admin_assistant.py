"""Assistant client (/admin/assistant) : conversations du chat, celles à reprendre par l'équipe d'abord.

Une conversation « à reprendre » (handoff) a aussi créé une notification et une alerte INES (Telegram).
On répond au client par e-mail, puis « Marquer comme traitée ».
"""
from datetime import datetime, timedelta

from flask import flash, redirect, render_template, request, url_for
from flask_login import login_required

from extensions import db
from routes.admin import admin_bp, admin_required


@admin_bp.route('/assistant')
@login_required
@admin_required
def assistant_conversations():
    from models.assistant import AssistantConversation as C
    show = request.args.get('show', 'todo')
    q = C.query
    if show == 'todo':
        q = q.filter(C.handoff_at.isnot(None), C.resolved_at.is_(None))
    elif show == 'handoff':
        q = q.filter(C.handoff_at.isnot(None))
    page = q.order_by(C.updated_at.desc()).paginate(page=request.args.get('page', 1, type=int), per_page=30,
                                                    error_out=False)
    since = datetime.utcnow() - timedelta(days=30)
    stats = {
        'todo': C.query.filter(C.handoff_at.isnot(None), C.resolved_at.is_(None)).count(),
        'month': C.query.filter(C.created_at >= since).count(),
        'handoff_month': C.query.filter(C.created_at >= since, C.handoff_at.isnot(None)).count(),
    }
    from services.assistant import MODELS, enabled
    model = ' puis '.join(MODELS) + (' en secours' if len(MODELS) > 1 else '')
    return render_template('admin/assistant.html', page=page, show=show, stats=stats, enabled=enabled(), model=model)


@admin_bp.route('/assistant/<int:conv_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def assistant_conversation(conv_id):
    from models.assistant import AssistantConversation, AssistantMessage
    from models.product import Product
    conv = AssistantConversation.query.get_or_404(conv_id)
    if request.method == 'POST':
        conv.resolved_at = None if conv.resolved_at else datetime.utcnow()
        db.session.commit()
        flash('Conversation marquée comme traitée.' if conv.resolved_at else 'Conversation rouverte.', 'success')
        return redirect(url_for('admin.assistant_conversation', conv_id=conv.id))
    messages = conv.messages.order_by(AssistantMessage.id).all()
    ids = {i for m in messages for i in m.product_ids()}
    products = {p.id: p for p in Product.query.filter(Product.id.in_(ids)).all()} if ids else {}
    return render_template('admin/assistant_conversation.html', conv=conv, messages=messages, products=products)
