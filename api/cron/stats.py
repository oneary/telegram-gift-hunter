"""
Vercel Cron Job: Generate statistics every 6 hours
"""
from flask import Flask, jsonify
import os
import sys
from datetime import datetime, timedelta

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from database.models import init_db, Gift, MonitoredChannel

app = Flask(__name__)

@app.route('/api/cron/stats', methods=['GET', 'POST'])
def generate_stats():
    """Generate and log statistics"""
    try:
        # Verify this is a Vercel Cron request
        auth_header = os.getenv('CRON_SECRET')
        if auth_header:
            request_auth = os.getenv('HTTP_AUTHORIZATION', '')
            if request_auth != f'Bearer {auth_header}':
                return jsonify({'error': 'Unauthorized'}), 401
        
        session, engine = init_db()
        
        # Calculate stats
        total_gifts = session.query(Gift).count()
        claimed_gifts = session.query(Gift).filter_by(claimed=True).count()
        active_channels = session.query(MonitoredChannel).filter_by(active=True).count()
        
        # Last 24 hours stats
        yesterday = datetime.utcnow() - timedelta(days=1)
        recent_gifts = session.query(Gift).filter(
            Gift.discovered_at >= yesterday
        ).count()
        
        session.close()
        
        stats = {
            'timestamp': datetime.utcnow().isoformat(),
            'total_gifts': total_gifts,
            'claimed_gifts': claimed_gifts,
            'unclaimed_gifts': total_gifts - claimed_gifts,
            'active_channels': active_channels,
            'gifts_last_24h': recent_gifts
        }
        
        print(f"📊 Stats generated: {stats}")
        
        return jsonify({
            'success': True,
            'stats': stats
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    app.run()
