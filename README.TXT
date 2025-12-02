ARIS INFRASTRUCTURE INTERNSHIP - ENGINEERING PROBLEMS
====================================================

This project contains solutions to 4 engineering problems for ARIS Infrastructure internship evaluation.

QUICK START
===========

Each problem is in its own folder. To run any solution:

1. Install Python 3.6 or higher
2. Go to the problem folder: cd "Problem X"
3. Install dependencies if needed (see each README)
4. Run: python solution.py

PROBLEMS OVERVIEW
================

Problem 1: Arithmetic Expression Parser
- Evaluates math expressions like "2+3*4"
- No dependencies needed
- Runs 523 test cases automatically

Problem 2: GPS Data Cleaning
- Cleans GPS data and creates interactive maps
- Needs: pip install folium numpy scikit-learn geopy
- Creates HTML maps you can open in browser

Problem 3: Meeting Scheduler  
- Finds best meeting times for multiple people
- No dependencies needed
- Runs 36 test cases automatically

Problem 4: Stock Chart Analysis
- Analyzes stock charts and predicts prices
- Needs: pip install Pillow numpy scikit-learn scipy pandas
- Includes comprehensive accuracy testing

FOLDER STRUCTURE
===============
ARIS/
├── README.TXT                                    # This file
├── Problem 1/
│   ├── solution.py                              # Main program
│   ├── README.TXT                               # How to run
│   ├── sample_input.txt                         # Example input
│   └── sample_output.txt                        # Expected output
├── Problem 2/
│   ├── solution.py                              # Main program
│   ├── README.TXT                               # How to run
│   ├── requirements.txt                         # Dependencies
│   ├── Problem2_input_gps_data_sample.json      # GPS data 1
│   ├── Problem2_input_gps_data_sample_2.json    # GPS data 2
│   ├── sample_input.txt                         # Input format
│   └── sample_output.txt                        # Expected output
├── Problem 3/
│   ├── solution.py                              # Main program
│   ├── README.TXT                               # How to run
│   ├── sample_input.txt                         # Example input
│   └── sample_output.txt                        # Expected output
└── Problem 4/
    ├── solution.py                              # Main program
    ├── test_cases.py                            # Comprehensive testing
    ├── README.TXT                               # How to run
    ├── requirements.txt                         # Dependencies
    ├── Problem4_input_Stock.png                 # Stock chart image
    ├── sample_input.txt                         # Input format
    └── sample_output.txt                        # Expected output

SYSTEM REQUIREMENTS
==================
- Python 3.6 or higher
- Windows, Mac, or Linux
- Internet connection (for installing packages)

VIRTUAL ENVIRONMENT (RECOMMENDED)
=================================
For Problems 2 and 4 that need extra packages:

```
# Create virtual environment
python -m venv myenv

# Activate it
# Windows:
myenv\Scripts\activate
# Mac/Linux:
source myenv/bin/activate

# Install packages
pip install -r requirements.txt

# Run the program
python solution.py
```

AI TOOL USED
============
AI Tool: Cursor AI

AUTHOR
======
Generated for ARIS Infrastructure Internship Evaluation
Date: November 2025
