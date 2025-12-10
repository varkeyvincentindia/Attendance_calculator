"""
In terminal Cron job is created 

crontab -e

0 9,10,11 * * * /usr/bin/python3 /path/to/script.py

"""

import subprocess
import csv
from datetime import datetime, timedelta
import os
import glob
import shutil
import logging
import json

os.chdir(os.path.dirname(os.path.abspath(__file__)))

with open('dates.json',"r") as file:
   value= json.load(file)

start_date= value['start_date']
end_date= value['end_date']
end_date_before_update= end_date

office_wifi_name= 'corporate_wifi_name'
wifi_finding_command= "/usr/sbin/networksetup -listpreferredwirelessnetworks en0| head -n 2"

# Get current date and time
now = datetime.now()
# Format date
date_str = now.strftime("%Y-%m-%d")
day_str = now.strftime("%A")


today = datetime.strptime(date_str, "%Y-%m-%d")
last_day = datetime.strptime(end_date, "%Y-%m-%d")

# Clear existing handlers to avoid duplicate logs
for handler in logging.root.handlers[:]:
    logging.root.removeHandler(handler)

#Create Logs directory if not already created
os.makedirs("logs/archive", exist_ok=True)

if today> last_day:
    with open('dates.json',"w") as file:
        d1 = datetime.strptime(value['end_date'], "%Y-%m-%d") + timedelta(1)
        d2 = datetime.strptime(value['end_date'], "%Y-%m-%d") + timedelta(91)
        start_date= d1.strftime("%Y-%m-%d")
        end_date= d2.strftime("%Y-%m-%d")
        data = {
            "start_date": start_date,
            "end_date": end_date
        }
        json.dump(data, file, indent=4)

log_file_name= f'logs/logs{start_date}_to_{end_date}.log'
# Configure logging to file only
logging.basicConfig(
    filename=log_file_name,
    filemode='a',  # Append to the same file across runs
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logging.info("Script execution starts:\n")
logging.info("Created directory logs/archives") 

#logging.info("This will go only to the log file.  2")
#logging.warning("This is a warning")
#logging.error("An error occurred")
#logging.critical("Critical issue")

if today> last_day:

    logging.info(f'We have passed the last day {today} --- {last_day}')
    # Pattern to match files
    # Delete the file in the desktop that tracks the number of days from start_date to end_date
    for file in glob.glob("/Users/varkeyv/Desktop/*_DaysCompleted"):
        os.remove(file)
        logging.info(f"Deleted the file : {file}") 
    
    #Rename the Attendance.csv file and move it to logs/archives
   

    if os.path.exists("Attendance.csv"):
        archiving_file= f"archived_attendance_{end_date_before_update}.csv"
        os.rename("Attendance.csv", archiving_file)
        logging.info(f'File Attendance.csv renamed to {archiving_file}')
        shutil.move(archiving_file, f"logs/archive/{archiving_file}")
        logging.info('File moved to logs/archive/')

try:
    result = subprocess.run(wifi_finding_command, capture_output=True, text=True, shell= True)  

    # logging.info stdout and stderr
    logging.info(f"Output after running the command {wifi_finding_command}: {result.stdout}")

    wifi_connected_info= result.stdout
    wifi_name_raw_output_list= wifi_connected_info.split('\n')
    connected_wifi_name= wifi_name_raw_output_list[1].strip()
    logging.info(f"Wifi your system is currently connected to: {connected_wifi_name}")

    if str(connected_wifi_name)== office_wifi_name:
        logging.info(f'You are connected to the {office_wifi_name} so you have visited the office today') 

        update_attendance= True

        if not os.path.exists("Attendance.csv"):
            with open("Attendance.csv", "w") as f:
                logging.info('Attendance.csv file created') 
                
        all_rows = list(csv.reader(open("Attendance.csv")))
        if not len(all_rows)== 0:
            last_row= all_rows[-1]
            logging.info(f'Last row in the Attendance.csv file {last_row}')

            if last_row[1]== date_str:
                update_attendance= False

        if update_attendance: 
            # Writing to a CSV file
            with open("Attendance.csv", mode="a", newline="") as file:
                writer = csv.writer(file)
                writer.writerows([[len(all_rows)+1, date_str, day_str]])

            old_file = f"/Users/varkey/Desktop/{len(all_rows)}_DaysCompleted"
            new_file = f"/Users/varkey/Desktop/{len(all_rows)+1}_DaysCompleted"

            if not os.path.exists(old_file):
                with open(old_file, "w") as f:
                    pass

            os.rename(old_file, new_file)

            logging.info("CSV file written successfully.")

except Exception as e:
    logging.error(f"Errors: {result.stderr}  {e}")

logging.info("Script execution Ends:\n\n")
