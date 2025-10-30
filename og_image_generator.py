"""
Dynamic OG Image Generator for Telegram Gift Hunter
Generates beautiful social preview images with live stats
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import io
import os

class OGImageGenerator:
    """Generate Open Graph images dynamically"""
    
    def __init__(self):
        self.width = 1200
        self.height = 630
        self.bg_gradient = [(102, 126, 234), (118, 75, 162)]  # Purple gradient
    
    def create_gradient(self, width, height, color1, color2):
        """Create a gradient background"""
        base = Image.new('RGB', (width, height), color1)
        top = Image.new('RGB', (width, height), color2)
        mask = Image.new('L', (width, height))
        mask_data = []
        for y in range(height):
            for x in range(width):
                mask_data.append(int(255 * (y / height)))
        mask.putdata(mask_data)
        base.paste(top, (0, 0), mask)
        return base
    
    def add_text_with_shadow(self, draw, text, position, font, fill='white', shadow_offset=3):
        """Add text with shadow effect"""
        x, y = position
        # Shadow
        draw.text((x + shadow_offset, y + shadow_offset), text, font=font, fill=(0, 0, 0, 100))
        # Main text
        draw.text((x, y), text, font=font, fill=fill)
    
    def generate(self, stats=None):
        """
        Generate OG image with optional stats
        
        Args:
            stats (dict): Optional stats dictionary with keys:
                - total_gifts: Total gifts found
                - unclaimed: Unclaimed gifts
                - active_channels: Active channels
        
        Returns:
            BytesIO: Image buffer
        """
        # Create gradient background
        img = self.create_gradient(self.width, self.height, 
                                   self.bg_gradient[0], self.bg_gradient[1])
        draw = ImageDraw.Draw(img, 'RGBA')
        
        # Try to use custom fonts, fallback to default
        try:
            title_font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 72)
            subtitle_font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 36)
            stats_font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 48)
            emoji_font = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 120)
        except:
            # Fallback to default font
            title_font = ImageFont.load_default()
            subtitle_font = ImageFont.load_default()
            stats_font = ImageFont.load_default()
            emoji_font = ImageFont.load_default()
        
        # Add emoji icon
        emoji = "🎁"
        emoji_bbox = draw.textbbox((0, 0), emoji, font=emoji_font)
        emoji_width = emoji_bbox[2] - emoji_bbox[0]
        emoji_x = (self.width - emoji_width) // 2
        draw.text((emoji_x, 80), emoji, font=emoji_font, embedded_color=True)
        
        # Add title
        title = "Telegram Gift Hunter"
        title_bbox = draw.textbbox((0, 0), title, font=title_font)
        title_width = title_bbox[2] - title_bbox[0]
        title_x = (self.width - title_width) // 2
        self.add_text_with_shadow(draw, title, (title_x, 240), title_font)
        
        # Add subtitle or stats
        if stats:
            # Show stats
            stats_y = 350
            stats_text = f"🎯 {stats.get('total_gifts', 0)} Gifts Found  •  ⚡ {stats.get('unclaimed', 0)} Available  •  📺 {stats.get('active_channels', 0)} Channels"
            stats_bbox = draw.textbbox((0, 0), stats_text, font=subtitle_font)
            stats_width = stats_bbox[2] - stats_bbox[0]
            stats_x = (self.width - stats_width) // 2
            self.add_text_with_shadow(draw, stats_text, (stats_x, stats_y), subtitle_font)
        else:
            # Default subtitle
            subtitle = "Never miss a gift code again"
            subtitle_bbox = draw.textbbox((0, 0), subtitle, font=subtitle_font)
            subtitle_width = subtitle_bbox[2] - subtitle_bbox[0]
            subtitle_x = (self.width - subtitle_width) // 2
            self.add_text_with_shadow(draw, subtitle, (subtitle_x, 350), subtitle_font)
            
            tagline = "Real-time monitoring • Auto-detection • Beautiful dashboard"
            tagline_bbox = draw.textbbox((0, 0), tagline, font=subtitle_font)
            tagline_width = tagline_bbox[2] - tagline_bbox[0]
            tagline_x = (self.width - tagline_width) // 2
            self.add_text_with_shadow(draw, tagline, (tagline_x, 420), subtitle_font, fill='rgba(255,255,255,0.9)')
        
        # Add footer badge
        footer_text = "Powered by Vercel"
        footer_bbox = draw.textbbox((0, 0), footer_text, font=subtitle_font)
        footer_width = footer_bbox[2] - footer_bbox[0]
        footer_x = (self.width - footer_width) // 2
        
        # Draw footer background
        padding = 20
        draw.rounded_rectangle(
            [(footer_x - padding, 520), (footer_x + footer_width + padding, 570)],
            radius=25,
            fill=(255, 255, 255, 30)
        )
        self.add_text_with_shadow(draw, footer_text, (footer_x, 530), subtitle_font, fill='rgba(255,255,255,0.95)')
        
        # Save to buffer
        buffer = io.BytesIO()
        img.save(buffer, format='PNG', optimize=True)
        buffer.seek(0)
        return buffer


def generate_og_image(stats=None):
    """Convenience function to generate OG image"""
    generator = OGImageGenerator()
    return generator.generate(stats)
