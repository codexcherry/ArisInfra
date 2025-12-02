PROBLEM 3: MEETING SCHEDULER
===========================

WHAT IT DOES
============
This program finds the best time for a meeting when multiple people are available.
It looks at everyone's busy schedule and finds free time slots.

FEATURES
========
- Finds earliest available meeting time
- Works with multiple people's schedules
- Handles any meeting duration
- Working hours: 9:00 AM to 5:00 PM only
- Can find all possible meeting times (not just the first one)

HOW TO RUN
==========

Step 1: Install Python
- Windows: Download from python.org
- Mac: Use brew install python3 or download from python.org
- Linux: Use sudo apt install python3 (Ubuntu) or equivalent

Step 2: Run the program
```
cd "Problem 3"
python solution.py
```

The program will run test cases automatically and show results.

FOLDER STRUCTURE
===============
Problem 3/
├── solution.py          # Main program file
├── README.TXT          # This file
├── sample_input.txt    # Example input format
└── sample_output.txt   # Expected output format

DEPENDENCIES
============
- Python 3.6 or higher
- No additional packages needed (uses built-in libraries only)

INPUT FORMAT
============
```
2 60                    # 2 people, 60 minute meeting
2                       # Person 1 has 2 busy periods
09:00 10:00            # Busy from 9-10 AM
12:00 13:00            # Busy from 12-1 PM
2                       # Person 2 has 2 busy periods  
11:00 12:30            # Busy from 11-12:30 PM
15:00 16:00            # Busy from 3-4 PM
```

OUTPUT FORMAT
=============
```
10:00 11:00            # Meeting can be scheduled 10-11 AM
```
or
```
NONE                   # No suitable time found
```

DETAILED ALGORITHM EXPLANATION
==============================

The solution uses an ultra-optimized Timeline Array with Difference Array technique.
This is one of the most efficient algorithms for interval scheduling problems.

HOW IT WORKS:
------------

1. TIMELINE ARRAY APPROACH
---------------------------

Instead of sorting and processing intervals, we use a fixed-size array:

- Creates array of size 480 (minutes from 9:00 AM to 5:00 PM)
- Each index represents one minute of the working day
- timeline[i] = number of people busy at minute i

Example:
  timeline[0] = number busy at 9:00 AM
  timeline[60] = number busy at 10:00 AM
  timeline[480] = number busy at 5:00 PM (end)

2. DIFFERENCE ARRAY TECHNIQUE (Key Optimization)
-------------------------------------------------

Instead of marking each minute in an interval (slow), we use difference arrays:

For each busy interval [start, end):
  - timeline[start] += 1      (mark start)
  - timeline[end] -= 1         (mark end)

Then convert to actual counts:
  for i from 1 to 480:
    timeline[i] += timeline[i-1]

This is MUCH faster than:
  for each minute in [start, end):
    timeline[minute] += 1

Example:
  Person 1 busy: 9:00-10:00 (minutes 0-60)
  Person 2 busy: 11:00-12:00 (minutes 120-180)
  
  Initial: timeline[0] = 1, timeline[60] = -1
           timeline[120] = 1, timeline[180] = -1
           (all others = 0)
  
  After conversion:
    timeline[0-59] = 1 (Person 1 busy)
    timeline[60-119] = 0 (both free)
    timeline[120-179] = 1 (Person 2 busy)
    timeline[180-479] = 0 (both free)

3. AVAILABILITY CALCULATION
---------------------------

For each minute i:
  available_people = total_people - timeline[i]
  
  If available_people >= quorum:
    minute i is available for meeting

4. FINDING MEETING SLOTS
------------------------

After building timeline, scan for continuous available periods:

  current_slot_start = None
  
  for each minute i from 0 to 480-duration:
    if timeline[i] indicates enough people available:
      if current_slot_start is None:
        current_slot_start = i
    else:
      if current_slot_start is not None:
        slot_duration = i - current_slot_start
        if slot_duration >= required_duration:
          Found a valid slot! [current_slot_start, i)
        current_slot_start = None

5. EXAMPLE EXECUTION
--------------------

Input:
  2 people, 60-minute meeting
  Person 1: busy 9:00-10:00, 12:00-13:00
  Person 2: busy 11:00-12:30, 15:00-16:00

Step 1: Build timeline
  timeline[0] = 1, timeline[60] = -1    (Person 1: 9-10)
  timeline[60] = 0, timeline[120] = 1  (Person 1: 12-13)
  timeline[120] = 1, timeline[150] = -1 (Person 2: 11-12:30)
  timeline[240] = 1, timeline[300] = -1 (Person 2: 15-16)

Step 2: Convert difference array
  timeline[0-59] = 1    (Person 1 busy)
  timeline[60-119] = 0  (Both free - AVAILABLE!)
  timeline[120-149] = 2 (Both busy)
  timeline[150-179] = 1 (Person 1 busy)
  timeline[180-239] = 0 (Both free - AVAILABLE!)
  timeline[240-299] = 1 (Person 2 busy)
  timeline[300-479] = 0 (Both free - AVAILABLE!)

Step 3: Find 60-minute slots
  Slot 1: [60, 120) = 10:00-11:00 ✓ (60 minutes, both free)
  Slot 2: [180, 240) = 12:00-13:00 ✗ (Person 1 busy at 12:00)
  Slot 3: [300, 360) = 14:00-15:00 ✓ (60 minutes, both free)

Step 4: Return earliest: 10:00-11:00

TIME COMPLEXITY: O(n)
---------------------
- Building timeline: O(n) where n = total busy intervals
- Converting difference array: O(480) = O(1) (fixed size)
- Finding slots: O(480) = O(1) (fixed size)
- Overall: O(n) - linear in number of intervals!

SPACE COMPLEXITY: O(1)
-----------------------
- Timeline array: Fixed size 480 (constant)
- No additional data structures needed
- Space doesn't grow with number of people or intervals

WHY THIS ALGORITHM IS OPTIMAL:
-------------------------------
1. O(n) time: Better than O(n log n) sorting approaches
2. O(1) space: Constant memory regardless of input size
3. Difference array: Enables O(1) range updates
4. Fixed timeline: No dynamic allocation needed
5. Single pass: Processes all intervals once

COMPARISON WITH OTHER APPROACHES:
---------------------------------
- Sweep Line: O(n log n) time, O(n) space (needs sorting)
- This approach: O(n) time, O(1) space (no sorting needed)
- Brute Force: O(n × 480) time (checks every minute for every interval)
- This approach: O(n + 480) = O(n) time (much faster)

EXAMPLE
=======
If Person A is busy 9-10 AM and Person B is busy 11-12 PM:
- Available slots: 10-11 AM, 12-5 PM
- For 60-minute meeting: Returns "10:00 11:00"

TESTING
=======
The program includes 36 test cases covering:
- Simple 2-person meetings
- Complex multi-person schedules
- Edge cases: no available time, single person
- Different meeting durations

AI TOOL USED
============
AI Tool: Cursor AI

AUTHOR
======
Generated for ARIS Infrastructure Internship Evaluation
Language: Python 3.x
Date: November 2025