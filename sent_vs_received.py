import mailbox
import datetime
import csv
import os
from collections import defaultdict

def clean_header(header_value):
    """
    Safely converts header values to strings for comparison.
    """
    if not isinstance(header_value, str):
        header_value = str(header_value)
    return header_value.lower()

def analyze_sent_vs_received(mbox_file_path, user_emails):
    """
    Analyzes an .mbox file to count sent vs. received emails per week.
    Supports multiple user email addresses.
    """
    if not os.path.exists(mbox_file_path):
        print(f"Error: The file '{mbox_file_path}' was not found.")
        return

    print(f"Analyzing {mbox_file_path} for sent vs. received counts...")
    print(f"User emails: {', '.join(user_emails)}")

    weekly_counts = defaultdict(lambda: {'sent': 0, 'received': 0})
    user_emails_lower = [email.lower() for email in user_emails]

    try:
        mbox = mailbox.mbox(mbox_file_path)
        for message in mbox:
            date_string = message.get("Date")
            from_header = message.get("From")
            to_header = message.get("To")

            if date_string and from_header:
                try:
                    # Parse the date and get the year and week number
                    date_obj = datetime.datetime.strptime(date_string[:-6].strip(), "%a, %d %b %Y %H:%M:%S")
                    year, week, _ = date_obj.isocalendar()

                    # Clean and check if the email was sent or received by any of the user emails
                    from_header_clean = clean_header(from_header)
                    to_header_clean = clean_header(to_header) if to_header else ""
                    
                    from_is_user = any(user_email in from_header_clean for user_email in user_emails_lower)
                    to_is_user = any(user_email in to_header_clean for user_email in user_emails_lower)

                    if from_is_user:
                        weekly_counts[(year, week)]['sent'] += 1
                    elif to_is_user:
                        weekly_counts[(year, week)]['received'] += 1
                except ValueError:
                    continue  # Skip messages with un-parsable date formats
    except Exception as e:
        print(f"An error occurred while processing the mailbox file: {e}")
        return

    # Write the data to a CSV file
    output_file = 'email_weekly_counts.csv'
    with open(output_file, 'w', newline='') as csvfile:
        fieldnames = ['Year', 'Week', 'Sent', 'Received']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        
        # Sort the data by year and week
        sorted_keys = sorted(weekly_counts.keys())
        for year, week in sorted_keys:
            writer.writerow({
                'Year': year,
                'Week': week,
                'Sent': weekly_counts[(year, week)]['sent'],
                'Received': weekly_counts[(year, week)]['received']
            })

    print(f"\nSuccessfully generated '{output_file}' with weekly email counts.")

if __name__ == "__main__":
    # 🚨 Replace 'path/to/your/Inbox.mbox' with the actual file path.
    # 🚨 Replace with your actual email addresses.
    mbox_file = 'mail.mbox'
    my_emails = ['vivekraja07@gmail.com', 'vrajasekar6@gatech.edu']
    analyze_sent_vs_received(mbox_file, my_emails)