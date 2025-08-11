import mailbox
from collections import Counter
import re
import os
import email.header

def clean_email(email_string):
    """
    Extracts the email address from a string that might contain a name.
    Example: "John Doe <john.doe@example.com>" -> "john.doe@example.com"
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

def analyze_mbox_file(mbox_file_path):
    """
    Analyzes an .mbox file to find the most common senders.
    """
    if not os.path.exists(mbox_file_path):
        print(f"Error: The file '{mbox_file_path}' was not found.")
        return

    print(f"Analyzing {mbox_file_path}...")
    
    sender_counter = Counter()

    try:
        mbox = mailbox.mbox(mbox_file_path)
        for message in mbox:
            from_header = message.get("From")
            if from_header:
                try:
                    sender_email = clean_email(from_header)
                    sender_counter[sender_email] += 1
                except Exception as e:
                    print(f"Warning: Could not process from header '{from_header}': {e}")
                    continue
    except Exception as e:
        print(f"An error occurred while processing the mailbox file: {e}")
        print(f"Error type: {type(e)}")
        import traceback
        traceback.print_exc()
        return

    print("\n--- Top 10 Most Common Senders ---")
    for sender, count in sender_counter.most_common(100):
        print(f"{count:<5} - {sender}")

if __name__ == "__main__":
    # Specify the path to your .mbox file here.
    # Replace 'path/to/your/Inbox.mbox' with the actual file path.
    mbox_file = 'mail.mbox'
    analyze_mbox_file(mbox_file)