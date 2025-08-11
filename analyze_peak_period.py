import mailbox
import datetime
import csv
import os
from collections import Counter, defaultdict
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import email.header

def clean_header(header_value):
    """
    Safely converts header values to strings for comparison.
    """
    if not isinstance(header_value, str):
        header_value = str(header_value)
    return header_value.lower()

def clean_email(email_string):
    """
    Extracts the email address from a string that might contain a name.
    """
    # Convert to string if it's not already
    if not isinstance(email_string, str):
        email_string = str(email_string)
    
    # Decode email headers that might be encoded
    try:
        decoded_string = email.header.decode_header(email_string)[0][0]
        if isinstance(decoded_string, bytes):
            decoded_string = decoded_string.decode('utf-8', errors='ignore')
        email_string = str(decoded_string)
    except:
        pass
    
    match = re.search(r'<(.*?)>', email_string)
    if match:
        return match.group(1).lower()
    return email_string.lower().strip()

def analyze_peak_period(mbox_file_path, user_emails, target_year=2020, target_week=10, months_before=3, months_after=3):
    """
    Analyzes the peak period around the specified week, including months before and after.
    """
    if not os.path.exists(mbox_file_path):
        print(f"Error: The file '{mbox_file_path}' was not found.")
        return

    print(f"Analyzing peak period around Week {target_week}, {target_year}...")
    print(f"User emails: {', '.join(user_emails)}")

    # Calculate date range
    target_date = datetime.datetime.strptime(f"{target_year}-W{target_week}-1", "%Y-W%W-%w")
    start_date = target_date - datetime.timedelta(days=months_before * 30)
    end_date = target_date + datetime.timedelta(days=months_after * 30)
    
    print(f"Analysis period: {start_date.strftime('%B %Y')} to {end_date.strftime('%B %Y')}")

    # Data structures
    daily_counts = defaultdict(lambda: {'sent': 0, 'received': 0})
    sender_counter = Counter()
    user_emails_lower = [email.lower() for email in user_emails]

    try:
        mbox = mailbox.mbox(mbox_file_path)
        for message in mbox:
            date_string = message.get("Date")
            from_header = message.get("From")
            to_header = message.get("To")

            if date_string and from_header:
                try:
                    # Parse the date
                    date_obj = datetime.datetime.strptime(date_string[:-6].strip(), "%a, %d %b %Y %H:%M:%S")
                    
                    # Check if within our analysis period
                    if start_date <= date_obj <= end_date:
                        date_key = date_obj.strftime('%Y-%m-%d')
                        
                        # Clean headers
                        from_header_clean = clean_header(from_header)
                        to_header_clean = clean_header(to_header) if to_header else ""
                        
                        # Check if sent or received
                        from_is_user = any(user_email in from_header_clean for user_email in user_emails_lower)
                        to_is_user = any(user_email in to_header_clean for user_email in user_emails_lower)

                        if from_is_user:
                            daily_counts[date_key]['sent'] += 1
                        elif to_is_user:
                            daily_counts[date_key]['received'] += 1
                            # Count senders for received emails
                            sender_email = clean_email(from_header)
                            sender_counter[sender_email] += 1
                            
                except ValueError:
                    continue  # Skip messages with un-parsable date formats
    except Exception as e:
        print(f"An error occurred while processing the mailbox file: {e}")
        return

    return daily_counts, sender_counter, start_date, end_date

def create_peak_period_visualization(daily_counts, start_date, end_date):
    """
    Create detailed visualization of the peak period.
    """
    # Convert to DataFrame for easier plotting
    dates = []
    sent_counts = []
    received_counts = []
    
    current_date = start_date
    while current_date <= end_date:
        date_key = current_date.strftime('%Y-%m-%d')
        dates.append(current_date)
        sent_counts.append(daily_counts[date_key]['sent'])
        received_counts.append(daily_counts[date_key]['received'])
        current_date += datetime.timedelta(days=1)
    
    df = pd.DataFrame({
        'Date': dates,
        'Sent': sent_counts,
        'Received': received_counts
    })
    df['Total'] = df['Sent'] + df['Received']
    
    # Create visualization
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(16, 12))
    
    # Plot 1: Daily email counts
    ax1.plot(df['Date'], df['Sent'], label='Sent', linewidth=2, alpha=0.8, color='blue')
    ax1.plot(df['Date'], df['Received'], label='Received', linewidth=2, alpha=0.8, color='red')
    ax1.fill_between(df['Date'], df['Received'], alpha=0.3, color='red')
    ax1.fill_between(df['Date'], df['Sent'], alpha=0.3, color='blue')
    ax1.set_title(f'Daily Email Activity Around Peak Period (Week 10, 2020)', fontsize=16, fontweight='bold')
    ax1.set_xlabel('Date')
    ax1.set_ylabel('Number of Emails')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    ax1.tick_params(axis='x', rotation=45)
    
    # Plot 2: 7-day moving average
    df['Sent_MA'] = df['Sent'].rolling(window=7).mean()
    df['Received_MA'] = df['Received'].rolling(window=7).mean()
    df['Total_MA'] = df['Total'].rolling(window=7).mean()
    
    ax2.plot(df['Date'], df['Sent_MA'], label='Sent (7-day avg)', linewidth=2, alpha=0.8, color='blue')
    ax2.plot(df['Date'], df['Received_MA'], label='Received (7-day avg)', linewidth=2, alpha=0.8, color='red')
    ax2.plot(df['Date'], df['Total_MA'], label='Total (7-day avg)', linewidth=3, alpha=0.9, color='purple')
    ax2.set_title('7-Day Moving Average Email Activity', fontsize=16, fontweight='bold')
    ax2.set_xlabel('Date')
    ax2.set_ylabel('Average Emails per Day')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    ax2.tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    plt.savefig('peak_period_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    return df

def print_peak_period_summary(daily_counts, sender_counter, start_date, end_date):
    """
    Print summary statistics for the peak period.
    """
    print("\n" + "="*70)
    print("PEAK PERIOD ANALYSIS SUMMARY")
    print("="*70)
    
    total_sent = sum(day['sent'] for day in daily_counts.values())
    total_received = sum(day['received'] for day in daily_counts.values())
    total_emails = total_sent + total_received
    
    print(f"📅 Analysis Period: {start_date.strftime('%B %d, %Y')} to {end_date.strftime('%B %d, %Y')}")
    print(f"📧 Total Emails: {total_emails:,}")
    print(f"📤 Sent: {total_sent:,} ({total_sent/total_emails*100:.1f}%)")
    print(f"📥 Received: {total_received:,} ({total_received/total_emails*100:.1f}%)")
    
    # Find the peak day
    peak_day = max(daily_counts.items(), key=lambda x: x[1]['sent'] + x[1]['received'])
    print(f"\n🔥 Peak Day: {peak_day[0]}")
    print(f"   Total: {peak_day[1]['sent'] + peak_day[1]['received']} emails")
    print(f"   Sent: {peak_day[1]['sent']}, Received: {peak_day[1]['received']}")
    
    # Average daily activity
    days_in_period = (end_date - start_date).days + 1
    avg_daily = total_emails / days_in_period
    print(f"\n📊 Average Daily Activity: {avg_daily:.1f} emails per day")
    
    print(f"\n📈 Top 100 Senders During This Period:")
    print("-" * 50)
    for i, (sender, count) in enumerate(sender_counter.most_common(100), 1):
        print(f"{i:3d}. {count:4d} - {sender}")

if __name__ == "__main__":
    import re
    
    # Configuration
    mbox_file = 'mail.mbox'
    my_emails = ['vivekraja07@gmail.com', 'vrajasekar6@gatech.edu']
    
    # Analyze the peak period
    daily_counts, sender_counter, start_date, end_date = analyze_peak_period(
        mbox_file, my_emails, target_year=2020, target_week=10, months_before=3, months_after=3
    )
    
    if daily_counts:
        # Create visualization
        print("\nCreating visualization...")
        df = create_peak_period_visualization(daily_counts, start_date, end_date)
        
        # Print summary
        print_peak_period_summary(daily_counts, sender_counter, start_date, end_date)
        
        print(f"\n✅ Peak period analysis saved as 'peak_period_analysis.png'")
    else:
        print("❌ No data found for the specified period.")
