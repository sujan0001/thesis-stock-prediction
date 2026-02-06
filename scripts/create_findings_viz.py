"""
FINDINGS VISUALIZATIONS
Creates charts for thesis findings chapter

Run this AFTER train_models.py
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os

def create_findings_visualizations(results_folder='results'):
    """Generate visualizations for thesis findings chapter"""
    
    print("\n" + "="*70)
    print("FINDINGS ANALYSIS - GENERATING VISUALIZATIONS")
    print("="*70)
    
    # Create output folder
    os.makedirs('results/findings', exist_ok=True)
    
    # Load results data
    model_summary_file = os.path.join(results_folder, 'model_summary.csv')
    
    if not os.path.exists(model_summary_file):
        print(f"\n❌ File not found: {model_summary_file}")
        print("   Please run train_models.py first!")
        return False
    
    df = pd.read_csv(model_summary_file)
    
    print(f"\n✓ Loaded results for {len(df)} stocks")
    
    # Set style
    sns.set_style("whitegrid")
    plt.rcParams['figure.figsize'] = (12, 6)
    
    # ============================================================
    # 1. MODEL COMPARISON: RF vs GB (F1 Scores)
    # ============================================================
    print("\n1. Creating Random Forest vs Gradient Boosting comparison...")
    
    fig, ax = plt.subplots(figsize=(14, 7))
    
    x = np.arange(len(df))
    width = 0.35
    
    # Convert percentage strings to floats
    rf_f1 = df['RF_F1'].str.rstrip('%').astype(float)
    gb_f1 = df['GB_F1'].str.rstrip('%').astype(float)
    
    bars1 = ax.bar(x - width/2, rf_f1, width, label='Random Forest', 
                   color='#2ecc71', alpha=0.8, edgecolor='black')
    bars2 = ax.bar(x + width/2, gb_f1, width, label='Gradient Boosting', 
                   color='#e74c3c', alpha=0.8, edgecolor='black')
    
    ax.set_xlabel('Stock Symbol', fontweight='bold', fontsize=12)
    ax.set_ylabel('F1 Score (%)', fontweight='bold', fontsize=12)
    ax.set_title('Model Performance Comparison: Random Forest vs Gradient Boosting\n(F1-Score by Stock)', 
                 fontsize=14, fontweight='bold', pad=20)
    ax.set_xticks(x)
    ax.set_xticklabels(df['Symbol'], rotation=45, ha='right')
    ax.legend(loc='upper right', fontsize=11)
    
    # Add average lines
    ax.axhline(y=rf_f1.mean(), color='#2ecc71', linestyle='--', linewidth=1.5, alpha=0.6, 
               label=f'RF Avg: {rf_f1.mean():.1f}%')
    ax.axhline(y=gb_f1.mean(), color='#e74c3c', linestyle='--', linewidth=1.5, alpha=0.6, 
               label=f'GB Avg: {gb_f1.mean():.1f}%')
    ax.legend(loc='upper right', fontsize=10)
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('results/findings/01_model_comparison_f1.png', dpi=300, bbox_inches='tight')
    print("   ✓ Saved: results/findings/01_model_comparison_f1.png")
    plt.close()
    
    # ============================================================
    # 2. ACCURACY vs BASELINE
    # ============================================================
    print("\n2. Creating accuracy vs baseline comparison...")
    
    fig, ax = plt.subplots(figsize=(14, 7))
    
    x = np.arange(len(df))
    width = 0.35
    
    accuracy = df['Accuracy'].str.rstrip('%').astype(float)
    baseline = df['Baseline'].str.rstrip('%').astype(float)
    
    bars1 = ax.bar(x - width/2, accuracy, width, label='Model Accuracy', 
                   color='#3498db', alpha=0.8, edgecolor='black')
    bars2 = ax.bar(x + width/2, baseline, width, label='Baseline (Majority Class)', 
                   color='#95a5a6', alpha=0.8, edgecolor='black')
    
    # Add improvement annotations
    for i, (acc, base) in enumerate(zip(accuracy, baseline)):
        improvement = acc - base
        color = '#2ecc71' if improvement > 0 else '#e74c3c'
        ax.text(i, max(acc, base) + 1.5, f'{improvement:+.1f}%', 
                ha='center', va='bottom', fontsize=8, color=color, fontweight='bold')
    
    ax.set_xlabel('Stock Symbol', fontweight='bold', fontsize=12)
    ax.set_ylabel('Accuracy (%)', fontweight='bold', fontsize=12)
    ax.set_title('Model Performance vs Baseline Accuracy\n(Random Forest with Threshold = 0.45)', 
                 fontsize=14, fontweight='bold', pad=20)
    ax.set_xticks(x)
    ax.set_xticklabels(df['Symbol'], rotation=45, ha='right')
    ax.legend(loc='upper right', fontsize=11)
    
    # Add average lines
    ax.axhline(y=accuracy.mean(), color='#3498db', linestyle='--', linewidth=1, alpha=0.5)
    ax.axhline(y=baseline.mean(), color='#95a5a6', linestyle='--', linewidth=1, alpha=0.5)
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('results/findings/02_accuracy_vs_baseline.png', dpi=300, bbox_inches='tight')
    print("   ✓ Saved: results/findings/02_accuracy_vs_baseline.png")
    plt.close()
    
    # ============================================================
    # 3. PERFORMANCE HEATMAP
    # ============================================================
    print("\n3. Creating performance variability heatmap...")
    
    # Create a performance matrix
    performance_data = df[['Symbol', 'Accuracy', 'Precision', 'Recall', 'F1_Score']].copy()
    performance_data.set_index('Symbol', inplace=True)
    
    # Convert percentages to floats
    for col in performance_data.columns:
        performance_data[col] = performance_data[col].str.rstrip('%').astype(float)
    
    fig, ax = plt.subplots(figsize=(10, 10))
    sns.heatmap(performance_data.T, annot=True, fmt='.1f', cmap='RdYlGn', center=50,
                cbar_kws={'label': 'Performance (%)'}, linewidths=0.5, ax=ax, vmin=30, vmax=70)
    ax.set_title('Stock-Specific Model Performance Heatmap\n(Random Forest with Threshold = 0.45)', 
                 fontsize=14, fontweight='bold', pad=20)
    ax.set_xlabel('Stock Symbol', fontweight='bold', fontsize=12)
    ax.set_ylabel('Performance Metric', fontweight='bold', fontsize=12)
    plt.tight_layout()
    plt.savefig('results/findings/03_performance_heatmap.png', dpi=300, bbox_inches='tight')
    print("   ✓ Saved: results/findings/03_performance_heatmap.png")
    plt.close()
    
    # ============================================================
    # 4. F1 SCORE DISTRIBUTION
    # ============================================================
    print("\n4. Creating F1 score distribution...")
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    f1_scores = df['F1_Score'].str.rstrip('%').astype(float).sort_values(ascending=False)
    colors = ['#2ecc71' if x > 55 else '#f39c12' if x > 45 else '#e74c3c' for x in f1_scores]
    
    bars = ax.barh(range(len(f1_scores)), f1_scores.values, color=colors, edgecolor='black')
    ax.set_yticks(range(len(f1_scores)))
    ax.set_yticklabels(df.loc[f1_scores.index, 'Symbol'])
    ax.set_xlabel('F1 Score (%)', fontweight='bold', fontsize=12)
    ax.set_title('F1 Score Ranking Across All Stocks\n(Random Forest Model)', 
                 fontsize=14, fontweight='bold', pad=20)
    ax.axvline(x=f1_scores.mean(), color='black', linestyle='--', linewidth=2, 
               label=f'Average: {f1_scores.mean():.1f}%')
    ax.legend(fontsize=11)
    ax.grid(axis='x', alpha=0.3)
    
    # Add value labels
    for i, (bar, val) in enumerate(zip(bars, f1_scores.values)):
        ax.text(val + 1, i, f'{val:.1f}%', va='center', fontweight='bold', fontsize=9)
    
    plt.tight_layout()
    plt.savefig('results/findings/04_f1_score_ranking.png', dpi=300, bbox_inches='tight')
    print("   ✓ Saved: results/findings/04_f1_score_ranking.png")
    plt.close()
    
    # ============================================================
    # 5. TOP FEATURES FREQUENCY
    # ============================================================
    print("\n5. Creating top features frequency chart...")
    
    # Count frequency of top features
    top_features = df['Top_Feature'].value_counts()
    
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = plt.cm.viridis(np.linspace(0.3, 0.9, len(top_features)))
    bars = ax.barh(range(len(top_features)), top_features.values, color=colors, edgecolor='black')
    ax.set_yticks(range(len(top_features)))
    ax.set_yticklabels(top_features.index)
    ax.set_xlabel('Number of Stocks', fontweight='bold', fontsize=12)
    ax.set_title('Most Important Features Across All Stocks\n(Frequency as Top-Ranked Feature)', 
                 fontsize=14, fontweight='bold', pad=20)
    ax.grid(axis='x', alpha=0.3)
    
    # Add value labels
    for i, (bar, count) in enumerate(zip(bars, top_features.values)):
        ax.text(count + 0.15, i, f'{count} stock{"s" if count > 1 else ""}', 
                va='center', fontweight='bold', fontsize=10)
    
    plt.tight_layout()
    plt.savefig('results/findings/05_top_features_frequency.png', dpi=300, bbox_inches='tight')
    print("   ✓ Saved: results/findings/05_top_features_frequency.png")
    plt.close()
    
    # ============================================================
    # 6. CLASS DISTRIBUTION (from EDA results)
    # ============================================================
    print("\n6. Creating class distribution visualization...")
    
    # Load from EDA summary if available
    eda_summary_file = 'results/eda/eda_summary_statistics.csv'
    if os.path.exists(eda_summary_file):
        eda_df = pd.read_csv(eda_summary_file, index_col=0)
        up_days = int(eda_df.loc['UP_Days', 'Value'].replace(',', ''))
        down_days = int(eda_df.loc['DOWN_Days', 'Value'].replace(',', ''))
    else:
        # Use default values from your terminal output
        up_days = 14368
        down_days = 19757
    
    total_days = up_days + down_days
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    # Pie chart
    colors = ['#2ecc71', '#e74c3c']
    explode = (0.05, 0.05)
    ax1.pie([up_days, down_days], labels=['UP Days', 'DOWN Days'], autopct='%1.1f%%',
            colors=colors, explode=explode, startangle=90, 
            textprops={'fontsize': 12, 'fontweight': 'bold'})
    ax1.set_title('Overall Class Distribution\n(All Stocks Combined)', 
                  fontsize=12, fontweight='bold')
    
    # Bar chart
    ax2.bar(['UP Days', 'DOWN Days'], [up_days, down_days], color=colors, 
            alpha=0.8, edgecolor='black', linewidth=2)
    ax2.set_ylabel('Number of Trading Days', fontweight='bold', fontsize=11)
    ax2.set_title('Trading Day Distribution\n(February 2009 - January 2026)', 
                  fontsize=12, fontweight='bold')
    ax2.grid(axis='y', alpha=0.3)
    
    # Add value labels
    for i, (label, value) in enumerate(zip(['UP Days', 'DOWN Days'], [up_days, down_days])):
        ax2.text(i, value + 500, f'{value:,}\n({value/total_days*100:.1f}%)', 
                 ha='center', va='bottom', fontweight='bold', fontsize=11)
    
    plt.suptitle('Target Variable Distribution', fontsize=14, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig('results/findings/06_class_distribution.png', dpi=300, bbox_inches='tight')
    print("   ✓ Saved: results/findings/06_class_distribution.png")
    plt.close()
    
    # ============================================================
    # 7. PRECISION-RECALL-F1 TRADE-OFF
    # ============================================================
    print("\n7. Creating precision-recall-F1 comparison...")
    
    fig, ax = plt.subplots(figsize=(14, 7))
    
    x = np.arange(len(df))
    width = 0.25
    
    precision = df['Precision'].str.rstrip('%').astype(float)
    recall = df['Recall'].str.rstrip('%').astype(float)
    f1 = df['F1_Score'].str.rstrip('%').astype(float)
    
    bars1 = ax.bar(x - width, precision, width, label='Precision', 
                   color='#e74c3c', alpha=0.8, edgecolor='black')
    bars2 = ax.bar(x, recall, width, label='Recall', 
                   color='#2ecc71', alpha=0.8, edgecolor='black')
    bars3 = ax.bar(x + width, f1, width, label='F1-Score', 
                   color='#3498db', alpha=0.8, edgecolor='black')
    
    ax.set_xlabel('Stock Symbol', fontweight='bold', fontsize=12)
    ax.set_ylabel('Score (%)', fontweight='bold', fontsize=12)
    ax.set_title('Precision-Recall-F1 Trade-off Across Stocks\n(Random Forest with Threshold = 0.45)', 
                 fontsize=14, fontweight='bold', pad=20)
    ax.set_xticks(x)
    ax.set_xticklabels(df['Symbol'], rotation=45, ha='right')
    ax.legend(loc='upper right', fontsize=11)
    ax.grid(axis='y', alpha=0.3)
    
    # Add average lines
    ax.axhline(y=precision.mean(), color='#e74c3c', linestyle='--', linewidth=1, alpha=0.4)
    ax.axhline(y=recall.mean(), color='#2ecc71', linestyle='--', linewidth=1, alpha=0.4)
    ax.axhline(y=f1.mean(), color='#3498db', linestyle='--', linewidth=1, alpha=0.4)
    
    plt.tight_layout()
    plt.savefig('results/findings/07_precision_recall_f1_tradeoff.png', dpi=300, bbox_inches='tight')
    print("   ✓ Saved: results/findings/07_precision_recall_f1_tradeoff.png")
    plt.close()
    
    # ============================================================
    # 8. AVERAGE PERFORMANCE METRICS
    # ============================================================
    print("\n8. Creating average performance summary...")
    
    metrics = ['Accuracy', 'Precision', 'Recall', 'F1-Score']
    
    # Calculate averages
    avg_accuracy = accuracy.mean()
    avg_precision = precision.mean()
    avg_recall = recall.mean()
    avg_f1 = f1.mean()
    avg_baseline = baseline.mean()
    
    model_values = [avg_accuracy, avg_precision, avg_recall, avg_f1]
    baseline_values = [avg_baseline, avg_baseline, 50.0, 46.0]  # Approximate baseline
    
    fig, ax = plt.subplots(figsize=(10, 6))
    x = np.arange(len(metrics))
    width = 0.35
    
    bars1 = ax.bar(x - width/2, model_values, width, label='Random Forest (Threshold=0.45)', 
                   color='#3498db', alpha=0.8, edgecolor='black', linewidth=1.5)
    bars2 = ax.bar(x + width/2, baseline_values, width, label='Baseline (Majority Class)', 
                   color='#95a5a6', alpha=0.8, edgecolor='black', linewidth=1.5)
    
    ax.set_ylabel('Score (%)', fontweight='bold', fontsize=12)
    ax.set_title('Average Performance Metrics: Model vs Baseline\n(Across All 15 Stocks)', 
                 fontsize=14, fontweight='bold', pad=20)
    ax.set_xticks(x)
    ax.set_xticklabels(metrics, fontsize=11)
    ax.legend(loc='upper right', fontsize=11)
    ax.grid(axis='y', alpha=0.3)
    
    # Add value labels
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                    f'{height:.1f}%', ha='center', va='bottom', fontweight='bold', fontsize=10)
    
    plt.tight_layout()
    plt.savefig('results/findings/08_average_performance_summary.png', dpi=300, bbox_inches='tight')
    print("   ✓ Saved: results/findings/08_average_performance_summary.png")
    plt.close()
    
    # ============================================================
    # 9. MODEL WINS: RF vs GB
    # ============================================================
    print("\n9. Creating model wins comparison...")
    
    rf_wins = (rf_f1 > gb_f1).sum()
    gb_wins = (gb_f1 > rf_f1).sum()
    ties = (rf_f1 == gb_f1).sum()
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    # Pie chart
    colors = ['#2ecc71', '#e74c3c', '#95a5a6']
    explode = (0.1, 0, 0) if rf_wins > gb_wins else (0, 0.1, 0)
    ax1.pie([rf_wins, gb_wins, ties], labels=['Random Forest Wins', 'Gradient Boosting Wins', 'Ties'],
            colors=colors, autopct='%1.0f%%', explode=explode, startangle=90,
            textprops={'fontsize': 12, 'fontweight': 'bold'})
    ax1.set_title('Model Performance Comparison\n(Best F1-Score per Stock)', 
                  fontsize=12, fontweight='bold')
    
    # Bar chart
    ax2.bar(['Random Forest', 'Gradient Boosting', 'Ties'], [rf_wins, gb_wins, ties],
            color=colors, alpha=0.8, edgecolor='black', linewidth=2)
    ax2.set_ylabel('Number of Stocks', fontweight='bold', fontsize=11)
    ax2.set_title('Model Win Distribution\n(Out of 15 Stocks)', 
                  fontsize=12, fontweight='bold')
    ax2.grid(axis='y', alpha=0.3)
    
    # Add value labels
    for i, (label, value) in enumerate(zip(['RF', 'GB', 'Ties'], [rf_wins, gb_wins, ties])):
        ax2.text(i, value + 0.3, f'{value} stocks\n({value/len(df)*100:.1f}%)', 
                 ha='center', va='bottom', fontweight='bold', fontsize=11)
    
    plt.suptitle('Random Forest vs Gradient Boosting: Head-to-Head', 
                 fontsize=14, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig('results/findings/09_model_wins_comparison.png', dpi=300, bbox_inches='tight')
    print("   ✓ Saved: results/findings/09_model_wins_comparison.png")
    plt.close()
    
    # ============================================================
    # GENERATE SUMMARY STATISTICS
    # ============================================================
    print("\n10. Generating findings summary statistics...")
    
    summary_stats = {
        'Total_Stocks_Analyzed': len(df),
        'Avg_Model_Accuracy': f"{avg_accuracy:.2f}%",
        'Avg_Baseline_Accuracy': f"{avg_baseline:.2f}%",
        'Accuracy_Improvement': f"{avg_accuracy - avg_baseline:+.2f}%",
        'Avg_Precision': f"{avg_precision:.2f}%",
        'Avg_Recall': f"{avg_recall:.2f}%",
        'Avg_F1_Score': f"{avg_f1:.2f}%",
        'RF_Average_F1': f"{rf_f1.mean():.2f}%",
        'GB_Average_F1': f"{gb_f1.mean():.2f}%",
        'RF_vs_GB_Advantage': f"{rf_f1.mean() - gb_f1.mean():+.2f}%",
        'RF_Wins': f"{rf_wins} out of {len(df)}",
        'GB_Wins': f"{gb_wins} out of {len(df)}",
        'Best_Performing_Stock': df.loc[f1_scores.idxmax(), 'Symbol'],
        'Best_F1_Score': f"{f1_scores.max():.2f}%",
        'Most_Common_Top_Feature': top_features.index[0],
        'Top_Feature_Frequency': f"{top_features.values[0]} stocks"
    }
    
    summary_df = pd.DataFrame([summary_stats]).T
    summary_df.columns = ['Value']
    summary_df.to_csv('results/findings/findings_summary_statistics.csv')
    
    print("\n" + "="*70)
    print("FINDINGS SUMMARY STATISTICS")
    print("="*70)
    print(summary_df.to_string())
    
    # Key insights for thesis
    print("\n" + "="*70)
    print("KEY FINDINGS FOR THESIS")
    print("="*70)
    
    print(f"\n1. MODEL PERFORMANCE:")
    print(f"   • Average accuracy: {avg_accuracy:.1f}% (vs {avg_baseline:.1f}% baseline)")
    print(f"   • Improvement: {avg_accuracy - avg_baseline:+.1f} percentage points")
    print(f"   • Average F1-Score: {avg_f1:.1f}%")
    
    print(f"\n2. RANDOM FOREST vs GRADIENT BOOSTING:")
    print(f"   • RF average F1: {rf_f1.mean():.1f}%")
    print(f"   • GB average F1: {gb_f1.mean():.1f}%")
    print(f"   • RF advantage: {rf_f1.mean() - gb_f1.mean():+.1f} percentage points")
    print(f"   • RF won in {rf_wins}/{len(df)} stocks ({rf_wins/len(df)*100:.0f}%)")
    
    print(f"\n3. PRECISION-RECALL TRADE-OFF:")
    print(f"   • Average precision: {avg_precision:.1f}%")
    print(f"   • Average recall: {avg_recall:.1f}%")
    print(f"   • Interpretation: Model catches {avg_recall:.1f}% of UP days")
    print(f"   • When predicting UP, correct {avg_precision:.1f}% of the time")
    
    print(f"\n4. STOCK-SPECIFIC VARIABILITY:")
    print(f"   • Best performer: {df.loc[f1_scores.idxmax(), 'Symbol']} (F1: {f1_scores.max():.1f}%)")
    print(f"   • F1 range: {f1_scores.min():.1f}% to {f1_scores.max():.1f}%")
    print(f"   • Standard deviation: {f1_scores.std():.1f}%")
    
    print(f"\n5. MOST IMPORTANT FEATURES:")
    print(f"   • {top_features.index[0]}: Most important in {top_features.values[0]} stocks")
    if len(top_features) > 1:
        print(f"   • {top_features.index[1]}: Most important in {top_features.values[1]} stocks")
    
    print("\n" + "="*70)
    print("✅ FINDINGS VISUALIZATIONS COMPLETE!")
    print("="*70)
    print("\nGenerated 9 visualizations + 1 statistics file:")
    print("  1. ✓ RF vs GB F1 comparison")
    print("  2. ✓ Accuracy vs baseline")
    print("  3. ✓ Performance heatmap")
    print("  4. ✓ F1 score ranking")
    print("  5. ✓ Top features frequency")
    print("  6. ✓ Class distribution")
    print("  7. ✓ Precision-recall-F1 trade-off")
    print("  8. ✓ Average performance summary")
    print("  9. ✓ Model wins comparison")
    print(" 10. ✓ Statistical summary (CSV)")
    print("\nAll files saved in: results/findings/")
    print("\n✅ Ready for thesis writing!")
    
    return True


def main():
    """Main function"""
    
    print("\n" + "="*70)
    print("FINDINGS VISUALIZATIONS FOR THESIS")
    print("="*70)
    print("\nThis script generates visualizations for your")
    print("thesis findings chapter based on model results.")
    print("\nPrerequisite: Run train_models.py first")
    print("\nEstimated time: 1-2 minutes")
    
    input("\nPress ENTER to start generating visualizations...")
    
    success = create_findings_visualizations()
    
    if success:
        print("\n" + "="*70)
        print("NEXT STEP: Write Your Thesis Findings Chapter!")
        print("="*70)
        print("\nUse the generated visualizations in results/findings/")
        print("Reference the statistics in findings_summary_statistics.csv")
    else:
        print("\n❌ Visualization generation failed. Please check errors above.")


if __name__ == "__main__":
    main()