import logging
from typing import Dict, List
from datetime import datetime, timedelta
from sqlalchemy import func

logger = logging.getLogger(__name__)

class ChannelScorer:
    """
    Score and rank channels based on gift-finding performance
    Helps prioritize monitoring of high-quality channels
    """
    
    def __init__(self, db_session):
        self.db_session = db_session
        
        # Scoring weights
        self.weights = {
            'gift_frequency': 0.35,      # How often gifts are posted
            'claim_success': 0.30,       # How often we successfully claim
            'gift_value': 0.20,          # Average value of gifts
            'recent_activity': 0.15,     # Recent gift posting activity
        }
    
    def calculate_score(self, channel_data: Dict) -> float:
        """
        Calculate quality score for a channel (0-100)
        
        Args:
            channel_data: Dictionary with channel statistics
            
        Returns:
            float: Quality score (0-100)
        """
        score = 0.0
        
        # Factor 1: Gift Frequency (gifts per week)
        weeks_monitored = max(channel_data.get('weeks_monitored', 1), 1)
        total_gifts = channel_data.get('total_gifts', 0)
        gifts_per_week = total_gifts / weeks_monitored
        
        # Normalize: 5+ gifts per week = perfect score
        frequency_score = min(gifts_per_week / 5.0, 1.0) * 100
        score += frequency_score * self.weights['gift_frequency']
        
        # Factor 2: Claim Success Rate
        gifts_attempted = channel_data.get('gifts_attempted', 0)
        gifts_claimed = channel_data.get('gifts_claimed', 0)
        
        if gifts_attempted > 0:
            success_rate = (gifts_claimed / gifts_attempted) * 100
        else:
            success_rate = 0
        
        score += success_rate * self.weights['claim_success']
        
        # Factor 3: Gift Value
        total_value = channel_data.get('total_gift_value', 0)
        if total_gifts > 0:
            avg_value = total_value / total_gifts
        else:
            avg_value = 0
        
        # Normalize: $10+ average = perfect score
        value_score = min(avg_value / 10.0, 1.0) * 100
        score += value_score * self.weights['gift_value']
        
        # Factor 4: Recent Activity (gifts in last 7 days)
        recent_gifts = channel_data.get('gifts_last_7_days', 0)
        
        # Normalize: 3+ recent gifts = perfect score
        recent_score = min(recent_gifts / 3.0, 1.0) * 100
        score += recent_score * self.weights['recent_activity']
        
        return round(score, 2)
    
    def get_channel_stats(self, channel_id: str) -> Dict:
        """
        Get comprehensive statistics for a channel
        
        Args:
            channel_id: Channel ID
            
        Returns:
            Dict with channel statistics
        """
        from database.models import Gift, MonitoredChannel
        
        channel = self.db_session.query(MonitoredChannel).filter_by(chat_id=channel_id).first()
        
        if not channel:
            return None
        
        # Get all gifts from this channel
        gifts = self.db_session.query(Gift).filter_by(source_chat_id=channel_id).all()
        
        # Calculate stats
        total_gifts = len(gifts)
        gifts_claimed = len([g for g in gifts if g.claimed])
        gifts_attempted = len([g for g in gifts if g.claim_attempts > 0])
        
        # Calculate gift values (estimate based on type)
        value_map = {
            'premium_gift': 5,
            'gift_link': 5,
            'tg_link': 5,
            'raw_code': 3,
        }
        
        total_value = sum(value_map.get(g.gift_type, 3) for g in gifts)
        
        # Recent activity (last 7 days)
        seven_days_ago = datetime.now() - timedelta(days=7)
        gifts_last_7_days = len([g for g in gifts if g.discovered_at >= seven_days_ago])
        
        # Weeks monitored
        if channel.added_at:
            days_monitored = (datetime.now() - channel.added_at).days
            weeks_monitored = max(days_monitored / 7.0, 0.1)
        else:
            weeks_monitored = 1
        
        return {
            'channel_id': channel_id,
            'channel_name': channel.chat_name,
            'total_gifts': total_gifts,
            'gifts_claimed': gifts_claimed,
            'gifts_attempted': max(gifts_attempted, total_gifts),
            'total_gift_value': total_value,
            'gifts_last_7_days': gifts_last_7_days,
            'weeks_monitored': weeks_monitored,
            'active': channel.active
        }
    
    def rank_all_channels(self) -> List[Dict]:
        """
        Rank all monitored channels by quality score
        
        Returns:
            List of dicts with channel info and scores, sorted by score
        """
        from database.models import MonitoredChannel
        
        channels = self.db_session.query(MonitoredChannel).filter_by(active=True).all()
        
        ranked_channels = []
        
        for channel in channels:
            stats = self.get_channel_stats(channel.chat_id)
            
            if stats:
                score = self.calculate_score(stats)
                
                ranked_channels.append({
                    'channel_id': channel.chat_id,
                    'channel_name': channel.chat_name,
                    'channel_username': channel.chat_username,
                    'score': score,
                    'stats': stats
                })
        
        # Sort by score (highest first)
        ranked_channels.sort(key=lambda x: x['score'], reverse=True)
        
        return ranked_channels
    
    def get_top_channels(self, limit: int = 10) -> List[Dict]:
        """
        Get top N channels by score
        
        Args:
            limit: Number of channels to return
            
        Returns:
            List of top channels
        """
        ranked = self.rank_all_channels()
        return ranked[:limit]
    
    def get_underperforming_channels(self, threshold: float = 30.0) -> List[Dict]:
        """
        Get channels performing below threshold score
        These might be candidates for removal
        
        Args:
            threshold: Minimum acceptable score
            
        Returns:
            List of underperforming channels
        """
        ranked = self.rank_all_channels()
        return [ch for ch in ranked if ch['score'] < threshold]
    
    def recommend_channels_to_remove(self, min_monitoring_days: int = 14) -> List[Dict]:
        """
        Recommend channels to stop monitoring
        Based on low performance after sufficient monitoring period
        
        Args:
            min_monitoring_days: Minimum days before considering removal
            
        Returns:
            List of channels recommended for removal
        """
        from database.models import MonitoredChannel
        
        cutoff_date = datetime.now() - timedelta(days=min_monitoring_days)
        
        old_channels = self.db_session.query(MonitoredChannel).filter(
            MonitoredChannel.added_at <= cutoff_date,
            MonitoredChannel.active == True
        ).all()
        
        recommendations = []
        
        for channel in old_channels:
            stats = self.get_channel_stats(channel.chat_id)
            
            if stats:
                score = self.calculate_score(stats)
                
                # Recommend removal if:
                # 1. Score < 20 (very low quality)
                # 2. No gifts in last 14 days
                # 3. No claimed gifts ever
                
                if (score < 20 or 
                    stats['gifts_last_7_days'] == 0 or 
                    stats['gifts_claimed'] == 0):
                    
                    recommendations.append({
                        'channel_id': channel.chat_id,
                        'channel_name': channel.chat_name,
                        'score': score,
                        'reason': self._get_removal_reason(stats, score)
                    })
        
        return recommendations
    
    def _get_removal_reason(self, stats: Dict, score: float) -> str:
        """Generate human-readable removal reason"""
        reasons = []
        
        if score < 20:
            reasons.append(f"Very low quality score ({score:.1f}/100)")
        
        if stats['gifts_last_7_days'] == 0:
            reasons.append("No gifts in last 7 days")
        
        if stats['gifts_claimed'] == 0:
            reasons.append("Never successfully claimed any gifts")
        
        if stats['total_gifts'] < 3:
            reasons.append(f"Very few gifts found ({stats['total_gifts']})")
        
        return "; ".join(reasons) if reasons else "Low performance"
    
    def get_summary_stats(self) -> Dict:
        """Get summary statistics across all channels"""
        from database.models import MonitoredChannel, Gift
        
        total_channels = self.db_session.query(MonitoredChannel).filter_by(active=True).count()
        total_gifts = self.db_session.query(Gift).count()
        total_claimed = self.db_session.query(Gift).filter_by(claimed=True).count()
        
        # Get top channel
        top_channels = self.get_top_channels(limit=1)
        top_channel_name = top_channels[0]['channel_name'] if top_channels else 'N/A'
        top_channel_score = top_channels[0]['score'] if top_channels else 0
        
        # Average score
        all_scores = [ch['score'] for ch in self.rank_all_channels()]
        avg_score = sum(all_scores) / len(all_scores) if all_scores else 0
        
        return {
            'total_channels': total_channels,
            'total_gifts_found': total_gifts,
            'total_gifts_claimed': total_claimed,
            'top_channel': top_channel_name,
            'top_channel_score': top_channel_score,
            'avg_channel_score': round(avg_score, 2),
            'high_quality_channels': len([s for s in all_scores if s >= 70]),
            'low_quality_channels': len([s for s in all_scores if s < 30])
        }
