import sys
import traceback
import subprocess
import os

LOG_FILE = r'c:\Users\nagam\OneDrive\Desktop\data\debug_log.txt'

with open(LOG_FILE, 'w') as f:
    f.write("DEBUG LOG START\n")
    try:
        # Check if streamlit is in path
        from streamlit import __version__ as st_ver
        f.write(f"Streamlit version: {st_ver}\n")
        
        # Check files
        matches_path = r"C:\Users\nagam\Downloads\data\matches.csv"
        deliveries_path = r"C:\Users\nagam\Downloads\data\deliveries.csv"
        
        f.write(f"Matches exists: {os.path.exists(matches_path)}\n")
        f.write(f"Deliveries exists: {os.path.exists(deliveries_path)}\n")
        
        # Try running streamlit's entry point check
        # This is just a test to see if external tools run
        f.write("Environment check finished.\n")
    except Exception:
        f.write("ERROR DETECTED:\n")
        f.write(traceback.format_exc())
