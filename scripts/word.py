"""
Colorful Word Cloud Generator for Machine Learning & NEPSE
Creates a vibrant, rectangular word cloud similar to stock market visualizations

Requirements:
pip install wordcloud matplotlib pillow numpy
"""

from wordcloud import WordCloud
import matplotlib.pyplot as plt
import numpy as np
import random

def generate_colorful_wordcloud():
    """Generate colorful word cloud with ML/NEPSE terms"""
    
    # Your terms with weights
    words_with_weights = {
        # Largest - main concepts
        'Machine Learning': 95,
        'Stock Market': 100,
        
        # Very large
        'NEPSE': 75,
        'investment': 70,
        'finance': 75,
        'money': 65,
        
        # Large
        'trade': 60,
        'exchange': 60,
        'business': 55,
        'index': 58,
        
        # Medium-large - your core ML terms
        'Directional Prediction': 48,
        'Classification': 45,
        'Price Movement': 45,
        'stocks': 50,
        'OHLCV': 42,
        'indicators': 40,
        
        # Medium
        'currency': 38,
        'financial': 38,
        'crisis': 36,
        'shares': 36,
        'decisions': 35,
        'economic': 35,
        'growth': 38,
        'investing': 36,
        'capital': 35,
        'trend': 35,
        'credit': 32,
        'data': 32,
        
        # Your ML metrics
        'Accuracy': 32,
        'Precision': 32,
        'Recall': 32,
        'F1-Score': 30,
        'Feature selection': 34,
        'Emerging markets': 34,
        
        # Supporting terms
        # 'broker': 28,
        # 'price': 30,
        # 'recession': 28,
        # 'forex': 28,
        # 'balance': 26,
        # 'loss': 26,
        # 'rise': 26,
        # 'sales': 26,
        # 'tax': 28,
        # 'impose': 26,
        # 'information': 28,
        # 'gold': 26,
        # 'buy': 28,
        # 'internet': 26,
        # 'idea': 24,
        # 'invest': 26,
        # 'crash': 28,
        # 'bank': 28,
        # 'standard': 24,
        # 'profit': 28,
        # 'analysis': 26,
        # 'funds': 24,
        # 'global': 24,
        # 'commerce': 24,
        # 'progress': 24,
        # 'dow': 22,
        # 'free': 22,
        # 'american': 24,
        # 'nasdaq': 24,
        # 'djia': 22,
        # 'algorithm': 28,
        # 'model': 30,
        # 'prediction': 32,
    }
    
    # Custom color function with vibrant colors matching the reference
    def color_func(word, font_size, position, orientation, random_state=None, **kwargs):
        colors = [
            '#8B1874',  # Dark purple/maroon
            '#C41E3A',  # Dark red
            '#E67E22',  # Orange
            '#F39C12',  # Yellow-orange
            '#D4AC0D',  # Gold/yellow
            '#7D6608',  # Olive/brown-yellow
            '#117A65',  # Dark teal
            '#1F618D',  # Dark blue
            '#6C3483',  # Purple
            '#A93226',  # Red
            '#BA4A00',  # Dark orange
            '#145A32',  # Dark green
        ]
        return random.choice(colors)
    
    # Create word cloud
    wordcloud = WordCloud(
        width=1600,
        height=800,
        background_color='white',
        color_func=color_func,
        relative_scaling=0.5,
        min_font_size=14,
        max_font_size=200,
        prefer_horizontal=1.0,  # All horizontal text like the reference
        random_state=42,
        font_path=None,  # Use default bold font
        collocations=False,
    ).generate_from_frequencies(words_with_weights)
    
    # Create figure
    fig, ax = plt.subplots(figsize=(20, 10), dpi=300)
    ax.imshow(wordcloud, interpolation='bilinear')
    ax.axis('off')
    plt.tight_layout(pad=0)
    
    # Save
    output_filename = 'ml_nepse_colorful_wordcloud.png'
    plt.savefig(output_filename, bbox_inches='tight', dpi=300, facecolor='white')
    print(f"✓ Colorful word cloud saved as: {output_filename}")
    
    # Display
    plt.show()

if __name__ == "__main__":
    print("Generating Colorful ML & NEPSE Word Cloud...")
    print("Using vibrant colors in rectangular layout...")
    generate_colorful_wordcloud()