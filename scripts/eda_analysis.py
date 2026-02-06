"""
EXPLORATORY DATA ANALYSIS WITH VISUALIZATIONS
Creates charts and correlation analysis for thesis

Run this AFTER clean_data.py and BEFORE train_models.py
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os

def create_eda_visualizations(data_folder='data/cleaned'):
    """Generate EDA visualizations for thesis"""
    
    print("\n" + "="*70)
    print("EXPLORATORY DATA ANALYSIS - GENERATING VISUALIZATIONS")
    print("="*70)
    
    # Create output folder
    os.makedirs('results/eda', exist_ok=True)
    
    # Load combined data
    combined_file = os.path.join(data_folder, 'all_stocks_cleaned.csv')
    
    if not os.path.exists(combined_file):
        print(f"\n❌ File not found: {combined_file}")
        print("   Please run clean_data.py first!")
        return False
    
    df = pd.read_csv(combined_file)
    df['Date'] = pd.to_datetime(df['Date'])
    
    print(f"\n✓ Loaded {len(df):,} rows from {df['Symbol'].nunique()} stocks")
    print(f"  Date range: {df['Date'].min().strftime('%Y-%m-%d')} to {df['Date'].max().strftime('%Y-%m-%d')}")
    
    # Set style
    sns.set_style("whitegrid")
    plt.rcParams['figure.figsize'] = (12, 6)
    
    # ============================================================
    # 1. TARGET DISTRIBUTION
    # ============================================================
    print("\n1. Creating target distribution plot...")
    plt.figure(figsize=(8, 6))
    target_counts = df['Target'].value_counts().sort_index()
    colors = ['#e74c3c', '#2ecc71']  # Red for DOWN, Green for UP
    plt.bar(['DOWN (0)', 'UP (1)'], target_counts.values, color=colors, edgecolor='black')
    plt.title('Distribution of UP vs DOWN Days (All Stocks)', fontsize=14, fontweight='bold')
    plt.ylabel('Number of Trading Days')
    plt.xlabel('Direction')
    
    # Add percentage labels
    for i, v in enumerate(target_counts.values):
        pct = v/len(df)*100
        plt.text(i, v + 200, f'{v:,}\n({pct:.1f}%)', ha='center', fontsize=11, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('results/eda/01_target_distribution.png', dpi=300, bbox_inches='tight')
    print("   ✓ Saved: results/eda/01_target_distribution.png")
    plt.close()
    
    # ============================================================
    # 2. FEATURE CORRELATION HEATMAP
    # ============================================================
    print("\n2. Creating correlation heatmap...")
    features = ['Close_Ratio_2', 'Close_Ratio_5', 'Close_Ratio_20', 
                'Close_Ratio_60', 'Close_Ratio_250',
                'Trend_2', 'Trend_5', 'Trend_20', 'Trend_60', 'Trend_250', 'Target']
    
    corr_matrix = df[features].corr()
    
    plt.figure(figsize=(12, 10))
    mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=1)  # Show only lower triangle
    sns.heatmap(corr_matrix, mask=mask, annot=True, fmt='.2f', cmap='RdYlGn', center=0,
                square=True, linewidths=1, cbar_kws={"shrink": 0.8}, vmin=-1, vmax=1)
    plt.title('Feature Correlation Matrix', fontsize=14, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.savefig('results/eda/02_correlation_heatmap.png', dpi=300, bbox_inches='tight')
    print("   ✓ Saved: results/eda/02_correlation_heatmap.png")
    plt.close()
    
    # ============================================================
    # 3. FEATURE IMPORTANCE TO TARGET
    # ============================================================
    print("\n3. Creating feature-target correlation...")
    target_corr = corr_matrix['Target'].drop('Target').sort_values(ascending=False)
    
    plt.figure(figsize=(10, 6))
    colors = ['#2ecc71' if x > 0 else '#e74c3c' for x in target_corr.values]
    bars = plt.barh(range(len(target_corr)), target_corr.values, color=colors, edgecolor='black')
    plt.yticks(range(len(target_corr)), target_corr.index)
    plt.xlabel('Correlation with Target (UP/DOWN)', fontweight='bold')
    plt.title('Feature Correlation with Next-Day Direction', fontsize=14, fontweight='bold')
    plt.axvline(x=0, color='black', linestyle='--', linewidth=1.5)
    
    # Add value labels
    for i, (bar, val) in enumerate(zip(bars, target_corr.values)):
        plt.text(val + 0.01 if val > 0 else val - 0.01, i, f'{val:.3f}', 
                va='center', ha='left' if val > 0 else 'right', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('results/eda/03_feature_target_correlation.png', dpi=300, bbox_inches='tight')
    print("   ✓ Saved: results/eda/03_feature_target_correlation.png")
    plt.close()
    
    # ============================================================
    # 4. PRICE TRENDS (Sample stocks)
    # ============================================================
    print("\n4. Creating price trend plots...")
    sample_stocks = sorted(df['Symbol'].unique())[:6]  # First 6 stocks alphabetically
    
    fig, axes = plt.subplots(2, 3, figsize=(16, 9))
    axes = axes.flatten()
    
    for idx, stock in enumerate(sample_stocks):
        stock_data = df[df['Symbol'] == stock].sort_values('Date')
        axes[idx].plot(stock_data['Date'], stock_data['Close'], linewidth=1.5, color='#3498db')
        axes[idx].set_title(f'{stock} Price Trend', fontweight='bold', fontsize=12)
        axes[idx].set_xlabel('Date', fontsize=10)
        axes[idx].set_ylabel('Close Price (NPR)', fontsize=10)
        axes[idx].grid(alpha=0.3)
        axes[idx].tick_params(axis='x', rotation=45)
    
    plt.suptitle('Stock Price Trends (Sample)', fontsize=16, fontweight='bold', y=1.00)
    plt.tight_layout()
    plt.savefig('results/eda/04_price_trends_sample.png', dpi=300, bbox_inches='tight')
    print("   ✓ Saved: results/eda/04_price_trends_sample.png")
    plt.close()
    
    # ============================================================
    # 5. CLOSE_RATIO DISTRIBUTION
    # ============================================================
    print("\n5. Creating Close_Ratio distribution...")
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # Close_Ratio_5
    axes[0].hist(df['Close_Ratio_5'].dropna(), bins=50, color='#3498db', edgecolor='black', alpha=0.7)
    axes[0].set_title('Distribution of 5-Day Close Ratio', fontweight='bold', fontsize=12)
    axes[0].set_xlabel('Close / 5-Day Average', fontsize=10)
    axes[0].set_ylabel('Frequency', fontsize=10)
    axes[0].axvline(x=1.0, color='red', linestyle='--', linewidth=2, label='Neutral (1.0)')
    axes[0].legend()
    axes[0].grid(alpha=0.3)
    
    # Close_Ratio_20
    axes[1].hist(df['Close_Ratio_20'].dropna(), bins=50, color='#e67e22', edgecolor='black', alpha=0.7)
    axes[1].set_title('Distribution of 20-Day Close Ratio', fontweight='bold', fontsize=12)
    axes[1].set_xlabel('Close / 20-Day Average', fontsize=10)
    axes[1].set_ylabel('Frequency', fontsize=10)
    axes[1].axvline(x=1.0, color='red', linestyle='--', linewidth=2, label='Neutral (1.0)')
    axes[1].legend()
    axes[1].grid(alpha=0.3)
    
    plt.suptitle('Momentum Indicator Distributions', fontsize=14, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig('results/eda/05_close_ratio_distribution.png', dpi=300, bbox_inches='tight')
    print("   ✓ Saved: results/eda/05_close_ratio_distribution.png")
    plt.close()
    
    # ============================================================
    # 6. TARGET BY CLOSE_RATIO_5 BINS
    # ============================================================
    print("\n6. Creating UP probability by momentum...")
    df_clean = df[df['Close_Ratio_5'].notna()].copy()
    df_clean['Momentum_Bin'] = pd.cut(df_clean['Close_Ratio_5'], 
                                       bins=[0, 0.95, 1.0, 1.05, 2.0],
                                       labels=['Strong Down\n(<0.95)', 'Weak Down\n(0.95-1.0)', 
                                              'Weak Up\n(1.0-1.05)', 'Strong Up\n(>1.05)'])
    
    momentum_target = df_clean.groupby('Momentum_Bin')['Target'].agg(['mean', 'count'])
    
    plt.figure(figsize=(10, 6))
    colors = ['#c0392b', '#e67e22', '#f39c12', '#27ae60']
    bars = plt.bar(range(len(momentum_target)), momentum_target['mean'], 
                   color=colors, edgecolor='black', linewidth=1.5)
    plt.xticks(range(len(momentum_target)), momentum_target.index)
    plt.ylabel('Probability of UP Next Day', fontweight='bold', fontsize=11)
    plt.title('UP Probability by 5-Day Momentum', fontsize=14, fontweight='bold')
    plt.axhline(y=0.5, color='black', linestyle='--', linewidth=1.5, label='50% (Random Guess)')
    plt.legend(fontsize=10)
    plt.grid(axis='y', alpha=0.3)
    
    # Add percentage and sample size annotations
    for i, (prob, count) in enumerate(zip(momentum_target['mean'], momentum_target['count'])):
        plt.text(i, prob + 0.02, f'{prob*100:.1f}%', ha='center', fontweight='bold', fontsize=11)
        plt.text(i, -0.05, f'n={count:,}', ha='center', fontsize=9, style='italic')
    
    plt.ylim(-0.08, max(momentum_target['mean']) + 0.1)
    plt.tight_layout()
    plt.savefig('results/eda/06_up_probability_by_momentum.png', dpi=300, bbox_inches='tight')
    print("   ✓ Saved: results/eda/06_up_probability_by_momentum.png")
    plt.close()
    
    # ============================================================
    # 7. GENERATE SUMMARY STATISTICS
    # ============================================================
    print("\n7. Generating statistical summary...")
    
    summary_stats = {
        'Total_Records': f"{len(df):,}",
        'Number_of_Stocks': df['Symbol'].nunique(),
        'Date_Range': f"{df['Date'].min().strftime('%Y-%m-%d')} to {df['Date'].max().strftime('%Y-%m-%d')}",
        'UP_Days': f"{df['Target'].sum():,}",
        'DOWN_Days': f"{(len(df) - df['Target'].sum()):,}",
        'UP_Percentage': f"{df['Target'].mean()*100:.2f}%",
        'DOWN_Percentage': f"{(1 - df['Target'].mean())*100:.2f}%",
        'Avg_Close_Price': f"NPR {df['Close'].mean():.2f}",
        'Avg_Volume': f"{df['Volume'].mean():.0f} shares",
        'Top_Correlated_Feature': target_corr.index[0],
        'Top_Correlation_Value': f"{target_corr.values[0]:.4f}",
        'Weakest_Correlated_Feature': target_corr.index[-1],
        'Weakest_Correlation_Value': f"{target_corr.values[-1]:.4f}"
    }
    
    summary_df = pd.DataFrame([summary_stats]).T
    summary_df.columns = ['Value']
    summary_df.to_csv('results/eda/eda_summary_statistics.csv')
    
    print("\n" + "="*70)
    print("EDA SUMMARY STATISTICS")
    print("="*70)
    print(summary_df.to_string())
    
    # Key insights
    print("\n" + "="*70)
    print("KEY INSIGHTS FROM EDA")
    print("="*70)
    print(f"\n1. TARGET BALANCE:")
    print(f"   • UP days: {df['Target'].mean()*100:.1f}%")
    print(f"   • DOWN days: {(1-df['Target'].mean())*100:.1f}%")
    print(f"   • Balance: {'Mild imbalance' if abs(df['Target'].mean() - 0.5) < 0.1 else 'Significant imbalance'}")
    
    print(f"\n2. FEATURE CORRELATIONS:")
    print(f"   • Strongest predictor: {target_corr.index[0]} (r={target_corr.values[0]:.3f})")
    print(f"   • Second strongest: {target_corr.index[1]} (r={target_corr.values[1]:.3f})")
    print(f"   • Weakest predictor: {target_corr.index[-1]} (r={target_corr.values[-1]:.3f})")
    
    print(f"\n3. MOMENTUM PATTERNS:")
    strong_up = momentum_target.loc['Strong Up\n(>1.05)', 'mean']
    strong_down = momentum_target.loc['Strong Down\n(<0.95)', 'mean']
    print(f"   • Strong upward momentum (>1.05) → {strong_up*100:.1f}% UP probability")
    print(f"   • Strong downward momentum (<0.95) → {strong_down*100:.1f}% UP probability")
    print(f"   • Predictive power: {(strong_up - strong_down)*100:.1f} percentage point difference")
    
    print("\n" + "="*70)
    print("✅ EDA COMPLETE!")
    print("="*70)
    print("\nGenerated 6 visualizations + 1 statistics file:")
    print("  1. ✓ Target distribution chart")
    print("  2. ✓ Correlation heatmap")
    print("  3. ✓ Feature-target correlation chart")
    print("  4. ✓ Price trends (sample stocks)")
    print("  5. ✓ Close ratio distributions")
    print("  6. ✓ UP probability by momentum")
    print("  7. ✓ Statistical summary (CSV)")
    print("\nAll files saved in: results/eda/")
    print("\n✅ Ready for model training!")
    
    return True


def main():
    """Main function"""
    
    print("\n" + "="*70)
    print("EXPLORATORY DATA ANALYSIS (EDA)")
    print("="*70)
    print("\nThis script generates visualizations and statistical")
    print("analysis for your thesis Chapter 4.")
    print("\nPrerequisite: Run clean_data.py first")
    print("\nEstimated time: 1-2 minutes")
    
    input("\nPress ENTER to start EDA...")
    
    success = create_eda_visualizations()
    
    if success:
        print("\n" + "="*70)
        print("NEXT STEP: Train ML Models")
        print("="*70)
        print("\nRun: python train_models.py")
    else:
        print("\n❌ EDA failed. Please check errors above.")


if __name__ == "__main__":
    main()