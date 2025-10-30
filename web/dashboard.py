from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import os
import sys
from datetime import datetime
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from database.models import init_db, Gift, MonitoredChannel
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, 
            template_folder='../templates',
            static_folder='../static')
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-me')
CORS(app)

session, engine = init_db()

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/gifts')
def get_gifts():
    """API endpoint to get all gifts"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 50, type=int)
    status_filter = request.args.get('status', 'all')
    
    query = session.query(Gift).order_by(Gift.discovered_at.desc())
    
    if status_filter == 'claimed':
        query = query.filter_by(claimed=True)
    elif status_filter == 'unclaimed':
        query = query.filter_by(claimed=False)
    
    total = query.count()
    gifts = query.limit(per_page).offset((page - 1) * per_page).all()
    
    return jsonify({
        'gifts': [gift.to_dict() for gift in gifts],
        'total': total,
        'page': page,
        'per_page': per_page,
        'pages': (total + per_page - 1) // per_page
    })

@app.route('/api/stats')
def get_stats():
    """API endpoint for statistics"""
    total_gifts = session.query(Gift).count()
    claimed = session.query(Gift).filter_by(claimed=True).count()
    unclaimed = total_gifts - claimed
    active_channels = session.query(MonitoredChannel).filter_by(active=True).count()
    total_channels = session.query(MonitoredChannel).count()
    
    recent_gifts = session.query(Gift).order_by(Gift.discovered_at.desc()).limit(5).all()
    
    gift_types = {}
    for gift in session.query(Gift).all():
        gift_types[gift.gift_type] = gift_types.get(gift.gift_type, 0) + 1
    
    return jsonify({
        'total_gifts': total_gifts,
        'claimed': claimed,
        'unclaimed': unclaimed,
        'active_channels': active_channels,
        'total_channels': total_channels,
        'recent_gifts': [gift.to_dict() for gift in recent_gifts],
        'gift_types': gift_types
    })

@app.route('/api/channels')
def get_channels():
    """API endpoint to get monitored channels"""
    channels = session.query(MonitoredChannel).order_by(
        MonitoredChannel.active.desc(),
        MonitoredChannel.gifts_found.desc()
    ).all()
    
    return jsonify({
        'channels': [channel.to_dict() for channel in channels]
    })

@app.route('/api/gift/<int:gift_id>/claim', methods=['POST'])
def mark_claimed(gift_id):
    """Mark a gift as claimed"""
    gift = session.query(Gift).get(gift_id)
    
    if not gift:
        return jsonify({'error': 'Gift not found'}), 404
    
    gift.claimed = True
    gift.claimed_at = datetime.utcnow()
    gift.claim_status = request.json.get('status', 'claimed')
    
    session.commit()
    
    return jsonify({'success': True, 'gift': gift.to_dict()})

@app.route('/api/gift/<int:gift_id>/unclaim', methods=['POST'])
def mark_unclaimed(gift_id):
    """Mark a gift as unclaimed"""
    gift = session.query(Gift).get(gift_id)
    
    if not gift:
        return jsonify({'error': 'Gift not found'}), 404
    
    gift.claimed = False
    gift.claimed_at = None
    gift.claim_status = 'unclaimed'
    
    session.commit()
    
    return jsonify({'success': True, 'gift': gift.to_dict()})

@app.route('/api/search')
def search_gifts():
    """Search gifts by code or source"""
    query_text = request.args.get('q', '')
    
    if not query_text:
        return jsonify({'gifts': []})
    
    gifts = session.query(Gift).filter(
        (Gift.gift_code.like(f'%{query_text}%')) |
        (Gift.source_chat_name.like(f'%{query_text}%')) |
        (Gift.gift_type.like(f'%{query_text}%'))
    ).order_by(Gift.discovered_at.desc()).limit(50).all()
    
    return jsonify({
        'gifts': [gift.to_dict() for gift in gifts],
        'count': len(gifts)
    })

def run_dashboard():
    """Run the dashboard"""
    host = os.getenv('WEB_HOST', '0.0.0.0')
    port = int(os.getenv('WEB_PORT', 5000))
    
    print(f"🚀 Dashboard running at http://{host}:{port}")
    app.run(host=host, port=port, debug=True)

if __name__ == '__main__':
    run_dashboard()
