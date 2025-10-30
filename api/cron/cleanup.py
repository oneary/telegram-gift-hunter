"""
Vercel Cron Job: Daily cleanup of old gifts
Runs at midnight UTC every day
"""
from flask import Flask, jsonify
import os
import sys
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from database.models import init_db, Gift

app = Flask(__name__)

@app.route('/api/cron/cleanup', methods=['GET', 'POST'])
def cleanup_old_gifts():
    """Remove claimed gifts older than 30 days"""
    try:
        # Verify this is a Vercel Cron request
        auth_header = os.getenv('CRON_SECRET')
        if auth_header:
            request_auth = os.getenv('HTTP_AUTHORIZATION', '')
            if request_auth != f'Bearer {auth_header}':
                return jsonify({'error': 'Unauthorized'}), 401
        
        session, engine = init_db()
        
        # Delete claimed gifts older than 30 days
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        deleted = session.query(Gift).filter(
            Gift.claimed == True,
            Gift.claimed_at < thirty_days_ago
        ).delete()
        
        session.commit()
        session.close()
        
        return jsonify({
            'success': True,
            'deleted_count': deleted,
            'timestamp': datetime.utcnow().isoformat()
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    app.run()
