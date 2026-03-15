# Apple Financial Dashboard
**Streamlit Application – Data Analytics Project**

## Project Overview
This project is an interactive financial dashboard for Apple Inc. (AAPL) built using Python and Streamlit.

The dashboard analyzes Apple’s:

- Historical stock performance
- Income statement data
- Balance sheet data

The purpose of the dashboard is to demonstrate data analytics concepts and visualization techniques using Python.

The dashboard allows users to:
- View historical stock data
- Visualize Apple’s closing stock price
- Explore financial statements
- Interact with financial datasets

---

## Project Files

The project contains the following files:

| File | Description |
|------|-------------|
| `app.py` | Main Streamlit application |
| `requirements.txt` | Python libraries required to run the app |
| `AAPL_Historical.csv` | Apple historical stock data |
| `AAPL_Income_Statement.csv` | Apple income statement data |
| `AAPL_Balance_Sheet.csv` | Apple balance sheet data |
| `README.md` | Instructions to run the project |

All files should be placed in the same folder.

Example folder structure:

```text
Apple_Financial_Dashboard/
├── app.py
├── requirements.txt
├── AAPL_Historical.csv
├── AAPL_Income_Statement.csv
├── AAPL_Balance_Sheet.csv
└── README.md
``` 

# How to Run the Project
## Step 1 — Open the project folder

Make sure althe  project files are saved in one folder.

Example location:

"C:\Users\cess\Desktop\AI and Data analytics"

## Step 2 — Open PowerShell or Command Prompt in the project folder

A simple way to do this:

- Open the project folder in File Explorer

- Click the address bar

- Type:
powershell

- Press Enter

This opens PowerShell directly in the correct folder.

## Step 3 — Check that all files are present

Run the following command:

dir

```text
You should see files similar to this:
├── app.py
├── requirements.txt
├── AAPL_Historical.csv
├── AAPL_Income_Statement.csv
├── AAPL_Balance_Sheet.csv
└── README.md
``` 


## Step 4 — Install the required libraries

Run this command:

pip install -r requirements.txt

- This installs the required Python packages used by the project.

## Step 5 — Run the Streamlit application

Run the following command:

python -m streamlit run app.py

- If successful, the terminal will show a local URL similar to:

Local URL: http://localhost:8501

## Step 6 — Open the dashboard in the browser

If the browser does not open automatically, manually open this link:

http://localhost:8501

You should now see the Apple Financial Dashboard

## Full Commands Summary

If all files are already in the same folder, the main commands to run are:

dir
pip install -r requirements.txt
python -m streamlit run app.py

## Example: If the folder is on Desktop

If the project is saved in this folder:

C:\Users\YourName\Desktop\Apple_Financial_Dashboard

You may also run the full process like this:

cd "C:\Users\YourName\Desktop\Apple_Financial_Dashboard"
dir
pip install -r requirements.txt
python -m streamlit run app.py

# Dashboard Features
## 1. Historical Stock Data

Displays Apple historical stock information such as:
- Date
- Open price
- Close price
- High
- Low
- Volume

## 2. Stock Price Visualization

Displays a line chart of Apple’s closing stock price over time.

## 3. Income Statement

Displays Apple’s income statement data for analysis.

## 4. Balance Sheet

Displays Apple’s balance sheet data for analysis.

# Troubleshooting
## Issue 1 — requirements.txt not found

This means the terminal is not inside the correct folder.

Use:

cd "C:\Users\YourName\Desktop\Apple_Financial_Dashboard"
dir

Then confirm that requirements.txt is visible.

## Issue 2 — app.py not found

This also means the terminal is in the wrong folder, or app.py is missing.

Run:

dir

Check if app.py appears in the file list.

## Issue 3 — streamlit is not recognized

Use this command instead:

python -m streamlit run app.py

If needed, install Streamlit manually using:

pip install streamlit
## Issue 4 — CSV files not found

Make sure these files are in the same folder as app.py:

AAPL_Historical.csv
AAPL_Income_Statement.csv
AAPL_Balance_Sheet.csv

# Technologies Used

- Python
- Streamlit
- Pandas
- Matplotlib
- NumPy
- CSV files (Kaggle as data source)

## Author

Student:
Cecille Olivarez

Project Title:
Apple Financial Dashboard

# Notes for Checking

This project was prepared as a local Streamlit application and does not require GitHub or source code management.

### To run the project successfully:

dir
pip install -r requirements.txt
python -m streamlit run app.py

Please ensure that:

- Python is installed

- All files are in one folder

- Required libraries are installed

The application is launched using the Streamlit command above

### Thank you for reviewing this project.