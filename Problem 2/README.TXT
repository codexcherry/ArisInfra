PROBLEM 2: GPS DATA CLEANING AND ROUTE VISUALIZATION
==================================================

WHAT IT DOES
============
This program cleans GPS data by removing bad points and creates an interactive map showing:
- Original GPS points (red dots)
- Clean GPS points (blue dots)  
- Places where vehicle was idle (green dots)

FEATURES
========
- Removes GPS errors and noise
- Smooths the route for better visualization
- Finds where the vehicle stopped (idling points)
- Creates interactive HTML maps you can open in browser
- Works with any GPS data in JSON format

HOW TO RUN
==========

Step 1: Install Python and dependencies
```
# Create virtual environment (recommended)
python -m venv gps_env

# Activate virtual environment
# Windows:
gps_env\Scripts\activate
# Mac/Linux:
source gps_env/bin/activate

# Install required packages
pip install -r requirements.txt
```

Step 2: Run the program
```
cd "Problem 2"
python solution.py
```

The program will:
1. Process both GPS data files
2. Create HTML map files you can open in browser
3. Show statistics about the cleaning process

FOLDER STRUCTURE
===============
Problem 2/
├── solution.py                              # Main program
├── README.TXT                              # This file
├── requirements.txt                        # List of needed packages
├── sample_input.txt                        # Input file names
├── sample_output.txt                       # What to expect
├── Problem2_input_gps_data_sample.json     # GPS data file 1
└── Problem2_input_gps_data_sample_2.json   # GPS data file 2

After running, you'll also get:
├── gps_analysis_dataset_1.html             # Interactive map 1
└── gps_analysis_dataset_2.html             # Interactive map 2

DEPENDENCIES
============
- Python 3.6 or higher
- folium (for creating maps)
- numpy (for calculations)
- scikit-learn (for clustering)
- geopy (for GPS calculations)
- scipy (for optimized spatial indexing - KD-tree)

Install with: pip install -r requirements.txt

DETAILED ALGORITHM EXPLANATION
==============================

The solution uses multiple advanced algorithms working together to clean GPS data
and identify patterns. Here's how each component works:

1. GPS JITTER DETECTION (Multi-Algorithm Approach)
---------------------------------------------------

The system uses FOUR different algorithms to detect bad GPS points:

A. STATISTICAL OUTLIER DETECTION:
   - Calculates distance between consecutive GPS points
   - Uses Interquartile Range (IQR) method to find outliers
   - Formula: Q1 - 1.5*IQR and Q3 + 1.5*IQR
   - Points outside this range are marked as jitter
   - Also uses standard deviation: points beyond mean ± 2.5*std are jitter

B. SPEED-BASED FILTERING:
   - Calculates speed between consecutive points using Haversine distance
   - Formula: speed = distance / time_difference
   - Flags points where speed > max_speed_kmh (default: 120 km/h)
   - Real vehicles can't move faster than this threshold

C. ACCELERATION-BASED FILTERING:
   - Calculates acceleration: (speed_change) / time_difference
   - Flags points where acceleration > max_acceleration (default: 10 m/s²)
   - Sudden speed changes indicate GPS errors, not real movement

D. GEOMETRIC DEVIATION ANALYSIS:
   - For each point, calculates deviation from expected trajectory
   - Uses angle between three consecutive points
   - If angle is too sharp (< 30° or > 150°), point is likely jitter
   - Measures perpendicular distance from point to line connecting neighbors

Final Decision: A point is marked as jitter if flagged by ANY algorithm.
This ensures we catch all types of GPS errors.

2. ROUTE SMOOTHING (Weighted Moving Average)
--------------------------------------------

After removing jitter points, the route is smoothed:

- Uses a sliding window (default: 5 points)
- For each point, calculates weighted average of nearby points
- Weight formula: weight = 1 / (1 + distance_from_center)
- Closer points have more influence than distant points
- This preserves important route features while removing noise

Example:
  Point at position i:
  - Takes points from i-2 to i+2 (5 point window)
  - Calculates weighted average of their lat/lon
  - Creates new smoothed point at position i

3. IDLING POINT DETECTION (Optimized with KD-Tree)
----------------------------------------------------

Uses optimized spatial indexing for efficient clustering:

A. KD-TREE SPATIAL INDEXING (OPTIMIZED):
   - Builds KD-tree data structure: O(n log n)
   - Enables fast spatial queries: O(log n) per point
   - Groups points within idling_radius (default: 20 meters)
   - Overall complexity: O(n log n) instead of O(n²)

B. DISTANCE-BASED CLUSTERING:
   - Uses Haversine distance for accurate ground distance
   - KD-tree finds all points within radius efficiently
   - Points close together form clusters

C. TEMPORAL VALIDATION:
   - Checks if cluster exists for minimum time (default: 120 seconds)
   - Calculates time span: last_point_time - first_point_time
   - Only clusters with sufficient time are marked as idling

D. MINIMUM POINTS REQUIREMENT:
   - Requires at least idling_min_points (default: 3) in cluster
   - Prevents false positives from single GPS errors

E. FALLBACK MODE:
   - If scipy is not available, uses brute force O(n²) method
   - Still functional but slower for large datasets

4. HAVERSINE DISTANCE CALCULATION
---------------------------------

Used throughout for accurate GPS distance calculations:

Formula:
  a = sin²(Δlat/2) + cos(lat1) × cos(lat2) × sin²(Δlon/2)
  c = 2 × atan2(√a, √(1−a))
  distance = R × c

Where:
  - R = Earth's radius (6,371,000 meters)
  - lat1, lon1 = first point coordinates
  - lat2, lon2 = second point coordinates
  - Δlat = difference in latitude
  - Δlon = difference in longitude

This gives accurate distance on Earth's curved surface.

TIME COMPLEXITY: O(n log n)
----------------------------
- Jitter detection: O(n log n) - statistical calculations
- Clustering: O(n log n) - KD-tree spatial indexing (OPTIMIZED)
- Smoothing: O(n) - single pass through points
- Overall: O(n log n) - optimal for this problem

SPACE COMPLEXITY: O(n)
-----------------------
- Stores all GPS points with metadata
- KD-tree structure: O(n) space
- Additional arrays for distances, speeds, clusters
- Linear space usage

OPTIMIZATION NOTES:
-------------------
- Idling detection optimized from O(n²) to O(n log n) using KD-tree
- Significant speedup for large GPS datasets (1000+ points)
- Maintains same accuracy as brute force method
- Automatic fallback to O(n²) if scipy not available

WHY THIS APPROACH IS EFFECTIVE:
--------------------------------
1. Multi-algorithm detection catches different error types
2. Statistical methods handle outliers automatically
3. Physical constraints (speed/acceleration) filter impossible movements
4. Clustering finds natural patterns in data
5. Smoothing preserves route while removing noise

INPUT FORMAT
============
GPS data should be JSON with this format:
```
[
  {
    "id": "unique-id",
    "gpstime": "2025-11-13 01:15:16+00:00",
    "lat": 19.4591066666667,
    "lon": 72.8851966666667
  }
]
```

OUTPUT
======
- HTML map files showing original, cleaned, and idle points
- Console output with statistics
- Interactive maps you can zoom and explore

AI TOOL USED
============
AI Tool: Cursor AI

AUTHOR
======
Generated for ARIS Infrastructure Internship Evaluation
Language: Python 3.x
Date: November 2025