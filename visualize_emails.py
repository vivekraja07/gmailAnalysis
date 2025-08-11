import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import numpy as np

def load_and_prepare_data(csv_file):
    """
    Load the CSV data and prepare it for visualization.
    """
    df = pd.read_csv(csv_file)
    
    # Convert Year and Week to datetime for better plotting
    df['Date'] = df.apply(lambda row: datetime.strptime(f"{row['Year']}-W{row['Week']}-1", "%Y-W%W-%w"), axis=1)
    
    # Calculate total emails per week
    df['Total'] = df['Sent'] + df['Received']
    
    # Calculate ratio of sent to received
    df['Sent_Ratio'] = df['Sent'] / (df['Total'] + 1e-10)  # Add small number to avoid division by zero
    
    return df

def create_visualizations(df):
    """
    Create multiple visualizations of the email data.
    """
    # Set up the plotting style
    plt.style.use('seaborn-v0_8')
    sns.set_palette("husl")
    
    # Create a figure with multiple subplots
    fig = plt.figure(figsize=(20, 16))
    
    # 1. Time series of sent vs received emails
    plt.subplot(3, 2, 1)
    plt.plot(df['Date'], df['Sent'], label='Sent', linewidth=2, alpha=0.8)
    plt.plot(df['Date'], df['Received'], label='Received', linewidth=2, alpha=0.8)
    plt.title('Email Activity Over Time', fontsize=14, fontweight='bold')
    plt.xlabel('Date')
    plt.ylabel('Number of Emails')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    
    # 2. Total emails per week
    plt.subplot(3, 2, 2)
    plt.plot(df['Date'], df['Total'], color='purple', linewidth=2)
    plt.title('Total Emails per Week', fontsize=14, fontweight='bold')
    plt.xlabel('Date')
    plt.ylabel('Total Emails')
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    
    # 3. Sent vs Received ratio over time
    plt.subplot(3, 2, 3)
    plt.plot(df['Date'], df['Sent_Ratio'], color='orange', linewidth=2)
    plt.axhline(y=0.5, color='red', linestyle='--', alpha=0.7, label='50% (Equal sent/received)')
    plt.title('Ratio of Sent to Total Emails', fontsize=14, fontweight='bold')
    plt.xlabel('Date')
    plt.ylabel('Sent Ratio')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    
    # 4. Monthly averages
    df_monthly = df.copy()
    df_monthly['YearMonth'] = df_monthly['Date'].dt.to_period('M')
    monthly_avg = df_monthly.groupby('YearMonth').agg({
        'Sent': 'mean',
        'Received': 'mean',
        'Total': 'mean'
    }).reset_index()
    monthly_avg['YearMonth'] = monthly_avg['YearMonth'].astype(str)
    
    plt.subplot(3, 2, 4)
    x_pos = np.arange(len(monthly_avg))
    width = 0.35
    
    plt.bar(x_pos - width/2, monthly_avg['Sent'], width, label='Sent (avg)', alpha=0.8)
    plt.bar(x_pos + width/2, monthly_avg['Received'], width, label='Received (avg)', alpha=0.8)
    plt.title('Monthly Average Email Activity', fontsize=14, fontweight='bold')
    plt.xlabel('Month')
    plt.ylabel('Average Emails per Week')
    plt.legend()
    plt.xticks(x_pos[::12], monthly_avg['YearMonth'][::12], rotation=45)  # Show every 12th month
    
    # 5. Yearly summary
    df_yearly = df.groupby('Year').agg({
        'Sent': 'sum',
        'Received': 'sum',
        'Total': 'sum'
    }).reset_index()
    
    plt.subplot(3, 2, 5)
    x_pos = np.arange(len(df_yearly))
    width = 0.35
    
    plt.bar(x_pos - width/2, df_yearly['Sent'], width, label='Sent', alpha=0.8)
    plt.bar(x_pos + width/2, df_yearly['Received'], width, label='Received', alpha=0.8)
    plt.title('Yearly Email Summary', fontsize=14, fontweight='bold')
    plt.xlabel('Year')
    plt.ylabel('Total Emails')
    plt.legend()
    plt.xticks(x_pos, df_yearly['Year'])
    
    # 6. Recent activity (last 2 years)
    recent_df = df[df['Date'] >= df['Date'].max() - timedelta(days=730)]
    
    plt.subplot(3, 2, 6)
    plt.plot(recent_df['Date'], recent_df['Sent'], label='Sent', linewidth=2, alpha=0.8)
    plt.plot(recent_df['Date'], recent_df['Received'], label='Received', linewidth=2, alpha=0.8)
    plt.title('Recent Email Activity (Last 2 Years)', fontsize=14, fontweight='bold')
    plt.xlabel('Date')
    plt.ylabel('Number of Emails')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    
    plt.tight_layout()
    plt.savefig('email_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    return df

def print_summary_statistics(df):
    """
    Print summary statistics about the email data.
    """
    print("\n" + "="*60)
    print("EMAIL ANALYSIS SUMMARY")
    print("="*60)
    
    total_sent = df['Sent'].sum()
    total_received = df['Received'].sum()
    total_emails = total_sent + total_received
    
    print(f"📧 Total Emails Analyzed: {total_emails:,}")
    print(f"📤 Total Sent: {total_sent:,} ({total_sent/total_emails*100:.1f}%)")
    print(f"📥 Total Received: {total_received:,} ({total_received/total_emails*100:.1f}%)")
    
    print(f"\n📅 Date Range: {df['Date'].min().strftime('%B %Y')} to {df['Date'].max().strftime('%B %Y')}")
    print(f"⏱️  Total Weeks: {len(df)}")
    
    # Most active weeks
    most_active_week = df.loc[df['Total'].idxmax()]
    print(f"\n🔥 Most Active Week: Week {most_active_week['Week']}, {most_active_week['Year']}")
    print(f"   Total: {most_active_week['Total']} emails ({most_active_week['Sent']} sent, {most_active_week['Received']} received)")
    
    # Recent activity
    recent_df = df[df['Date'] >= df['Date'].max() - timedelta(days=90)]
    recent_avg = recent_df['Total'].mean()
    print(f"\n📊 Recent Activity (Last 90 days): {recent_avg:.1f} emails per week on average")
    
    # Sent vs received trend
    early_ratio = df.head(52)['Sent_Ratio'].mean()  # First year
    recent_ratio = df.tail(52)['Sent_Ratio'].mean()  # Last year
    print(f"\n📈 Sent/Received Trend:")
    print(f"   Early period: {early_ratio*100:.1f}% sent")
    print(f"   Recent period: {recent_ratio*100:.1f}% sent")

if __name__ == "__main__":
    try:
        # Load and prepare the data
        print("Loading email data...")
        df = load_and_prepare_data('email_weekly_counts.csv')
        
        # Create visualizations
        print("Creating visualizations...")
        df = create_visualizations(df)
        
        # Print summary statistics
        print_summary_statistics(df)
        
        print(f"\n✅ Visualization saved as 'email_analysis.png'")
        
    except FileNotFoundError:
        print("❌ Error: 'email_weekly_counts.csv' not found. Please run sent_vs_received.py first.")
    except Exception as e:
        print(f"❌ Error: {e}")
