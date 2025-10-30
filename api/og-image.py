"""
Dynamic OG Image API Endpoint
Generates social preview images with live stats
"""
from flask import Flask, send_file, request
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from database.models import init_db, Gift, MonitoredChannel
from og_image_generator import generate_og_image

app = Flask(__name__)

@app.route('/api/og-image', methods=['GET'])
@app.route('/api/og-image.png', methods=['GET'])
def og_image():
    """Generate OG image with optional live stats"""
    try:
        # Check if live stats are requested
        include_stats = request.args.get('stats', 'false').lower() == 'true'
        
        stats = None
        if include_stats:
            # Fetch live stats from database
            session, engine = init_db()
            
            total_gifts = session.query(Gift).count()
            unclaimed = session.query(Gift).filter_by(claimed=False).count()
            active_channels = session.query(MonitoredChannel).filter_by(active=True).count()
            
            session.close()
            
            stats = {
                'total_gifts': total_gifts,
                'unclaimed': unclaimed,
                'active_channels': active_channels
            }
        
        # Generate image
        image_buffer = generate_og_image(stats)
        
        return send_file(
            image_buffer,
            mimetype='image/png',
            as_attachment=False,
            download_name='og-image.png',
            max_age=3600  # Cache for 1 hour
        )
    
    except Exception as e:
        print(f"OG Image generation error: {e}")
        # Return a simple error message
        return str(e), 500

if __name__ == '__main__':
    app.run()
