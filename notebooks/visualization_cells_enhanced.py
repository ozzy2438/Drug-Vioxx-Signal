# Enhanced Visualization Cells with Annotations
# This file contains improved visualization code for the presentation notebook

# ============================================================================
# CELL 14: Enhanced Signal Distribution Visualization
# ============================================================================

enhanced_signal_viz = '''
# Visualize signal distribution with ENHANCED ANNOTATIONS
fig, axes = plt.subplots(2, 2, figsize=(18, 14))

# 1. PRR Distribution with Threshold Line
axes[0, 0].hist(np.log10(top_100_signals['prr'].head(100)), bins=30, color='coral',
                edgecolor='black', alpha=0.7)

# Add PRR threshold reference line
axes[0, 0].axvline(x=np.log10(2.0), color='red', linestyle='--', linewidth=3, label='FDA Threshold (PRR=2.0)')

# Annotation for threshold
axes[0, 0].annotate('FDA Signal Threshold\\n(PRR ≥ 2.0)',
                   xy=(np.log10(2.0), 15), xytext=(np.log10(2.0)+1, 20),
                   arrowprops=dict(arrowstyle='->', color='red', lw=2.5),
                   fontsize=12, color='red', fontweight='bold',
                   bbox=dict(boxstyle='round,pad=0.6', facecolor='yellow', alpha=0.8))

# Highlight extreme values region
axes[0, 0].axvspan(np.log10(10), np.log10(top_100_signals['prr'].max()),
                  alpha=0.2, color='red', label='Extreme Signals (PRR>10)')

axes[0, 0].set_xlabel('Log10(PRR)', fontsize=13, fontweight='bold')
axes[0, 0].set_ylabel('Frequency', fontsize=13, fontweight='bold')
axes[0, 0].set_title('Distribution of PRR Values (Top 100)\\n🔍 Most signals far exceed threshold!',
                    fontsize=15, fontweight='bold')
axes[0, 0].legend(loc='upper right', fontsize=11)
axes[0, 0].grid(alpha=0.4, linestyle=':', linewidth=1.2)

# 2. Count Distribution with Minimum Cases Line
axes[0, 1].hist(np.log10(top_100_signals['count'].head(100)), bins=30, color='skyblue',
                edgecolor='black', alpha=0.7)

# Add minimum cases threshold
axes[0, 1].axvline(x=np.log10(3), color='green', linestyle='--', linewidth=3, label='Min Cases (N=3)')

# Annotation
axes[0, 1].annotate('Minimum Case\\nRequirement (N≥3)',
                   xy=(np.log10(3), 12), xytext=(np.log10(3)+0.5, 18),
                   arrowprops=dict(arrowstyle='->', color='green', lw=2.5),
                   fontsize=12, color='green', fontweight='bold',
                   bbox=dict(boxstyle='round,pad=0.6', facecolor='lightgreen', alpha=0.8))

# Highlight high-count region
axes[0, 1].axvspan(np.log10(10), np.log10(top_100_signals['count'].max()),
                  alpha=0.2, color='blue', label='High Volume (N>10)')

axes[0, 1].set_xlabel('Log10(Count)', fontsize=13, fontweight='bold')
axes[0, 1].set_ylabel('Frequency', fontsize=13, fontweight='bold')
axes[0, 1].set_title('Distribution of Case Counts (Top 100)\\n📊 Well-supported signals',
                    fontsize=15, fontweight='bold')
axes[0, 1].legend(loc='upper right', fontsize=11)
axes[0, 1].grid(alpha=0.4, linestyle=':', linewidth=1.2)

# 3. PRR vs Count scatter with ENHANCED annotations
scatter = axes[1, 0].scatter(top_100_signals['count'].head(100),
                            top_100_signals['prr'].head(100),
                            alpha=0.7, s=150, c=top_100_signals['chi2'].head(100),
                            cmap='viridis', edgecolors='black', linewidths=1.5)

# Add reference lines
axes[1, 0].axhline(y=2, color='red', linestyle='--', linewidth=2, alpha=0.7, label='PRR Threshold')
axes[1, 0].axvline(x=3, color='green', linestyle='--', linewidth=2, alpha=0.7, label='Min Cases')

# Highlight "sweet spot" region
axes[1, 0].fill_between([10, top_100_signals['count'].max()], 10,
                        top_100_signals['prr'].max(),
                        alpha=0.15, color='gold', label='High Priority Zone')

# Annotate highest PRR signal
max_prr_idx = top_100_signals['prr'].head(100).idxmax()
max_prr_row = top_100_signals.iloc[max_prr_idx]
axes[1, 0].annotate(f"{max_prr_row['drug'].upper()}\\nPRR={max_prr_row['prr']:.0f}",
                   xy=(max_prr_row['count'], max_prr_row['prr']),
                   xytext=(max_prr_row['count']*0.5, max_prr_row['prr']*0.5),
                   arrowprops=dict(arrowstyle='fancy', color='red', lw=2.5,
                                 connectionstyle='arc3,rad=0.3'),
                   fontsize=11, color='darkred', fontweight='bold',
                   bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', alpha=0.9))

axes[1, 0].set_xlabel('Number of Cases (N)', fontsize=13, fontweight='bold')
axes[1, 0].set_ylabel('PRR', fontsize=13, fontweight='bold')
axes[1, 0].set_title('PRR vs Case Count (Top 100 Signals)\\n⚠️ Strongest signals have both high PRR AND sufficient cases',
                    fontsize=15, fontweight='bold')
axes[1, 0].set_xscale('log')
axes[1, 0].set_yscale('log')
axes[1, 0].legend(loc='upper right', fontsize=10)
axes[1, 0].grid(alpha=0.4, linestyle=':', linewidth=1.2)

cbar = plt.colorbar(scatter, ax=axes[1, 0])
cbar.set_label('Chi-square (Statistical Significance)', fontsize=12, fontweight='bold')

# 4. High Priority Signal Count with ANNOTATIONS
priority_counts = pd.DataFrame({
    'Category': ['All Signals\\nDetected', 'High Priority\\n(PRR>10, N>10)'],
    'Count': [1000726, len(high_priority)]
})
bars = axes[1, 1].bar(priority_counts['Category'], priority_counts['Count'],
                      color=['lightblue', 'red'], edgecolor='black', linewidth=2.5, alpha=0.8)

# Add value labels on bars
for idx, bar in enumerate(bars):
    height = bar.get_height()
    count = int(height)
    percentage = (count / 1000726 * 100) if idx == 1 else 100

    axes[1, 1].text(bar.get_x() + bar.get_width()/2., height * 1.1,
                    f'{count:,}\\n({percentage:.1f}%)',
                    ha='center', va='bottom', fontweight='bold', fontsize=13,
                    bbox=dict(boxstyle='round,pad=0.4', facecolor='white', alpha=0.9))

    # Add annotation arrow pointing to high priority bar
    if idx == 1:
        axes[1, 1].annotate('Manageable\\nfor Review!',
                           xy=(bar.get_x() + bar.get_width()/2., height),
                           xytext=(bar.get_x() + bar.get_width()/2. + 0.3, height * 3),
                           arrowprops=dict(arrowstyle='->', color='darkred', lw=3),
                           fontsize=14, color='darkred', fontweight='bold',
                           bbox=dict(boxstyle='round,pad=0.6', facecolor='lightcoral', alpha=0.9))

axes[1, 1].set_ylabel('Number of Signals', fontsize=13, fontweight='bold')
axes[1, 1].set_title('Signal Prioritization Strategy\\n🎯 97.5% reduction through smart filtering!',
                    fontsize=15, fontweight='bold')
axes[1, 1].set_yscale('log')
axes[1, 1].grid(alpha=0.4, axis='y', linestyle=':', linewidth=1.2)

# Add text box with filtering criteria
textstr = 'Filtering Criteria:\\n• PRR > 10 (much higher than expected)\\n• N > 10 (sufficient evidence)\\n• Chi² ≥ 4.0 (statistically significant)'
props = dict(boxstyle='round', facecolor='lightyellow', alpha=0.9, edgecolor='orange', linewidth=2)
axes[1, 1].text(0.98, 0.65, textstr, transform=axes[1, 1].transAxes, fontsize=11,
                verticalalignment='top', horizontalalignment='right', bbox=props, fontweight='bold')

plt.tight_layout()
plt.savefig(RESULTS_DIR / 'signals' / 'signal_analysis_overview_enhanced.png', dpi=300, bbox_inches='tight')
plt.show()

print("\\n✅ Enhanced signal distribution analysis complete!")
'''

# ============================================================================
# CELL 18: Enhanced Confusion Matrix
# ============================================================================

enhanced_confusion_matrix = '''
# Enhanced Confusion Matrix Visualization
from sklearn.metrics import confusion_matrix

y_true = validation_results['true_label']
y_pred = validation_results['predicted_signal']

cm = confusion_matrix(y_true, y_pred)
tn, fp, fn, tp = cm.ravel()

fig, ax = plt.subplots(figsize=(12, 10))

# Create heatmap with enhanced styling
sns.heatmap(cm, annot=True, fmt='d', cmap='RdYlGn', cbar=True,
            xticklabels=['Predicted\\nNegative', 'Predicted\\nPositive'],
            yticklabels=['True\\nNegative', 'True\\nPositive'],
            ax=ax, annot_kws={'size': 18, 'weight': 'bold'},
            linewidths=3, linecolor='black', cbar_kws={'label': 'Count'})

ax.set_title('Confusion Matrix - Algorithm Performance\\n📊 Visual breakdown of prediction accuracy',
            fontsize=17, fontweight='bold', pad=25)
ax.set_ylabel('Actual Label (Ground Truth from CRESCENDDI)', fontsize=14, fontweight='bold')
ax.set_xlabel('Predicted Label (Our Algorithm)', fontsize=14, fontweight='bold')

# Add detailed annotations for each quadrant
# True Negatives (top-left)
ax.text(0.5, 0.5, f'✓ Correct\\nNon-Signal\\nRejection',
        ha='center', va='center', transform=ax.transData,
        fontsize=11, color='darkgreen', fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.5', facecolor='lightgreen', alpha=0.6))

# False Positives (top-right)
ax.text(1.5, 0.5, f'✗ False\\nAlarm\\n(Type I Error)',
        ha='center', va='center', transform=ax.transData,
        fontsize=11, color='darkred', fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.5', facecolor='lightcoral', alpha=0.6))

# False Negatives (bottom-left)
ax.text(0.5, 1.5, f'✗ Missed\\nSignal\\n(Type II Error)',
        ha='center', va='center', transform=ax.transData,
        fontsize=11, color='darkred', fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.5', facecolor='lightcoral', alpha=0.6))

# True Positives (bottom-right)
ax.text(1.5, 1.5, f'✓ Correct\\nSignal\\nDetection',
        ha='center', va='center', transform=ax.transData,
        fontsize=11, color='darkgreen', fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.5', facecolor='lightgreen', alpha=0.6))

# Add metrics summary box
sensitivity = tp / (tp + fn)
specificity = tn / (tn + fp)
precision = tp / (tp + fp)
accuracy = (tp + tn) / (tp + tn + fp + fn)

metrics_text = f'''Performance Metrics:
━━━━━━━━━━━━━━━━━━━━
✓ True Positives:  {tp:,}
✓ True Negatives:  {tn:,}
✗ False Positives: {fp:,}
✗ False Negatives: {fn:,}

Sensitivity: {sensitivity:.1%}
Specificity: {specificity:.1%}
Precision:   {precision:.1%}
Accuracy:    {accuracy:.1%}'''

props = dict(boxstyle='round,pad=0.8', facecolor='lightyellow', alpha=0.95,
            edgecolor='orange', linewidth=3)
ax.text(0.5, -0.35, metrics_text, ha='center', transform=ax.transAxes,
        fontsize=12, fontweight='bold', family='monospace', bbox=props)

plt.tight_layout()
plt.savefig(RESULTS_DIR / 'validation' / 'confusion_matrix_enhanced.png', dpi=300, bbox_inches='tight')
plt.show()

print("\\n✅ Enhanced confusion matrix visualization complete!")
'''

# ============================================================================
# CELL 22: Enhanced Successful Detections
# ============================================================================

enhanced_successful_detections = '''
# Enhanced Successful Detections Visualization
fig, axes = plt.subplots(1, 2, figsize=(18, 8))

# Top drugs by successful signal detection
top_drugs = true_positives['drug'].value_counts().head(15)
bars1 = axes[0].barh(range(len(top_drugs)), top_drugs.values,
                     color=plt.cm.Blues(np.linspace(0.4, 0.9, len(top_drugs))),
                     edgecolor='black', linewidth=1.5)

# Highlight top 3
for i in range(3):
    bars1[i].set_color('gold')
    bars1[i].set_edgecolor('darkgoldenrod')
    bars1[i].set_linewidth(3)

    # Add star annotation for top 3
    axes[0].text(top_drugs.values[i] + 0.5, i, '⭐', fontsize=20, va='center')

axes[0].set_yticks(range(len(top_drugs)))
axes[0].set_yticklabels(top_drugs.index, fontweight='bold')
axes[0].set_xlabel('Number of Successfully Detected Signals', fontsize=13, fontweight='bold')
axes[0].set_title('Top 15 Drugs with Successfully Detected Signals\\n🏆 Top 3 highlighted in gold',
                 fontsize=15, fontweight='bold')
axes[0].grid(alpha=0.4, axis='x', linestyle=':', linewidth=1.2)
axes[0].invert_yaxis()

# Add value labels
for i, (drug, count) in enumerate(zip(top_drugs.index, top_drugs.values)):
    axes[0].text(count + 1, i, f'{count}',
                va='center', fontweight='bold', fontsize=11,
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))

# Annotation for top drug
axes[0].annotate(f'{top_drugs.index[0]}\\n{top_drugs.values[0]} signals detected',
                xy=(top_drugs.values[0], 0), xytext=(top_drugs.values[0]*0.5, -1.5),
                arrowprops=dict(arrowstyle='->', color='darkgreen', lw=2.5),
                fontsize=12, color='darkgreen', fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.5', facecolor='lightgreen', alpha=0.9))

# Top events successfully detected
top_events = true_positives['crescenddi_event'].value_counts().head(15)
bars2 = axes[1].barh(range(len(top_events)), top_events.values,
                     color=plt.cm.Reds(np.linspace(0.4, 0.9, len(top_events))),
                     edgecolor='black', linewidth=1.5)

# Highlight top 3
for i in range(3):
    bars2[i].set_color('orange')
    bars2[i].set_edgecolor('darkorange')
    bars2[i].set_linewidth(3)

    # Add star annotation for top 3
    axes[1].text(top_events.values[i] + 0.5, i, '⭐', fontsize=20, va='center')

axes[1].set_yticks(range(len(top_events)))
axes[1].set_yticklabels(top_events.index, fontweight='bold')
axes[1].set_xlabel('Number of Detected Drug-Event Pairs', fontsize=13, fontweight='bold')
axes[1].set_title('Top 15 Adverse Events Successfully Detected\\n🏆 Top 3 highlighted in orange',
                 fontsize=15, fontweight='bold')
axes[1].grid(alpha=0.4, axis='x', linestyle=':', linewidth=1.2)
axes[1].invert_yaxis()

# Add value labels
for i, (event, count) in enumerate(zip(top_events.index, top_events.values)):
    axes[1].text(count + 1, i, f'{count}',
                va='center', fontweight='bold', fontsize=11,
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))

# Annotation for top event
axes[1].annotate(f'{top_events.index[0]}\\n{top_events.values[0]} drugs detected',
                xy=(top_events.values[0], 0), xytext=(top_events.values[0]*0.5, -1.5),
                arrowprops=dict(arrowstyle='->', color='darkred', lw=2.5),
                fontsize=12, color='darkred', fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.5', facecolor='lightcoral', alpha=0.9))

plt.tight_layout()
plt.savefig(RESULTS_DIR / 'validation' / 'successful_detections_enhanced.png', dpi=300, bbox_inches='tight')
plt.show()

print("\\n✅ Enhanced successful detection analysis complete!")
'''

# Save to file
print("Enhanced visualization cells created!")
print("These can be copied into the notebook to replace existing cells 14, 18, and 22")
