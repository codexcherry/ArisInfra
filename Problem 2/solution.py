#!/usr/bin/env python3

import json
import math
import numpy as np
from datetime import datetime
from typing import List, Dict, Set
from dataclasses import dataclass
import statistics
import folium

# For optimized idling detection
try:
    from scipy.spatial import KDTree
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False
    print("Warning: scipy not available. Using fallback idling detection (slower).")

@dataclass
class GPSPoint:
    """Enhanced GPS point with processing metadata"""
    id: str
    gpstime: str
    lat: float
    lon: float
    timestamp: datetime = None
    is_jitter: bool = False
    is_idling: bool = False
    speed_kmh: float = 0.0
    acceleration: float = 0.0
    distance_to_next: float = 0.0
    time_to_next: float = 0.0
    deviation_score: float = 0.0
    cluster_id: int = -1

class OptimalGPSProcessor:
    """
    Optimal GPS data processor with advanced algorithms for jitter detection,
    route smoothing, and idling point identification.
    
    Time Complexity: O(n log n) for processing n GPS points
    - Jitter detection: O(n log n)
    - Route smoothing: O(n)
    - Idling detection: O(n log n) with KD-tree (O(n²) fallback without scipy)
    
    Space Complexity: O(n) for storing processed data
    """
    
    def __init__(self, config: Dict = None):
        """Initialize with configurable parameters for different scenarios"""
        self.config = config or {
            # Jitter detection parameters
            'max_speed_kmh': 120,           # Maximum realistic speed
            'max_acceleration': 10,         # Maximum acceleration (m/s²)
            'distance_threshold': 100,      # Outlier distance threshold (meters)
            'speed_deviation_factor': 2.5,  # Standard deviation multiplier
            
            # Smoothing parameters
            'smoothing_window': 5,          # Moving average window
            'min_movement_distance': 5,     # Minimum distance for movement (meters)
            
            # Idling detection parameters
            'idling_radius': 20,            # Radius for idling cluster (meters)
            'idling_min_time': 120,         # Minimum idling time (seconds)
            'idling_min_points': 3,         # Minimum points for idling cluster
            
            # Visualization parameters
            'map_zoom': 13,
            'jitter_color': 'red',
            'clean_color': 'blue',
            'idling_color': 'orange'
        }
    
    def haversine_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        Calculate the great circle distance between two points on Earth.
        
        Returns distance in meters.
        Time Complexity: O(1)
        """
        # Convert decimal degrees to radians
        lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
        
        # Haversine formula
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        # Radius of earth in meters
        r = 6371000
        return c * r
    
    def calculate_speed(self, p1: GPSPoint, p2: GPSPoint) -> float:
        """
        Calculate speed between two GPS points in km/h.
        
        Time Complexity: O(1)
        """
        if not p1.timestamp or not p2.timestamp:
            return 0.0
        
        distance_m = self.haversine_distance(p1.lat, p1.lon, p2.lat, p2.lon)
        time_diff = abs((p2.timestamp - p1.timestamp).total_seconds())
        
        if time_diff == 0:
            return 0.0
        
        speed_ms = distance_m / time_diff
        return speed_ms * 3.6  # Convert m/s to km/h
    
    def parse_gps_data(self, data: List[Dict]) -> List[GPSPoint]:
        """
        Parse raw GPS data into GPSPoint objects with enhanced metadata.
        
        Time Complexity: O(n)
        Space Complexity: O(n)
        """
        points = []
        
        for item in data:
            # Parse timestamp
            timestamp = datetime.fromisoformat(item['gpstime'].replace('Z', '+00:00'))
            
            point = GPSPoint(
                id=item['id'],
                gpstime=item['gpstime'],
                lat=float(item['lat']),
                lon=float(item['lon']),
                timestamp=timestamp
            )
            points.append(point)
        
        # Sort by timestamp for chronological processing
        points.sort(key=lambda p: p.timestamp)
        
        # Calculate speeds, distances, and accelerations
        for i in range(len(points) - 1):
            curr, next_point = points[i], points[i + 1]
            
            # Distance and time to next point
            curr.distance_to_next = self.haversine_distance(
                curr.lat, curr.lon, next_point.lat, next_point.lon
            )
            curr.time_to_next = (next_point.timestamp - curr.timestamp).total_seconds()
            
            # Speed calculation
            if curr.time_to_next > 0:
                curr.speed_kmh = (curr.distance_to_next / curr.time_to_next) * 3.6
        
        # Calculate accelerations
        for i in range(1, len(points) - 1):
            prev_speed = points[i-1].speed_kmh / 3.6  # Convert to m/s
            curr_speed = points[i].speed_kmh / 3.6
            time_diff = points[i].time_to_next
            
            if time_diff > 0:
                points[i].acceleration = abs(curr_speed - prev_speed) / time_diff
        
        return points
    
    def detect_jitters_multi_algorithm(self, points: List[GPSPoint]) -> Set[int]:
        """
        Advanced jitter detection using multiple algorithms:
        1. Speed-based outlier detection
        2. Acceleration-based filtering
        3. Geometric deviation analysis
        4. Statistical outlier detection
        
        Time Complexity: O(n log n)
        Space Complexity: O(n)
        """
        jitter_indices = set()
        n = len(points)
        
        if n < 3:
            return jitter_indices
        
        # Algorithm 1: Speed-based outlier detection
        speeds = [p.speed_kmh for p in points if p.speed_kmh > 0]
        if speeds:
            speed_mean = statistics.mean(speeds)
            speed_std = statistics.stdev(speeds) if len(speeds) > 1 else 0
            speed_threshold = speed_mean + self.config['speed_deviation_factor'] * speed_std
            
            for i, point in enumerate(points):
                if (point.speed_kmh > self.config['max_speed_kmh'] or 
                    point.speed_kmh > speed_threshold):
                    jitter_indices.add(i)
        
        # Algorithm 2: Acceleration-based filtering
        for i, point in enumerate(points):
            if point.acceleration > self.config['max_acceleration']:
                jitter_indices.add(i)
        
        # Algorithm 3: Geometric deviation analysis
        for i in range(1, n - 1):
            prev_point = points[i - 1]
            curr_point = points[i]
            next_point = points[i + 1]
            
            # Calculate expected position based on linear interpolation
            time_ratio = (curr_point.timestamp - prev_point.timestamp).total_seconds() / \
                        (next_point.timestamp - prev_point.timestamp).total_seconds()
            
            expected_lat = prev_point.lat + time_ratio * (next_point.lat - prev_point.lat)
            expected_lon = prev_point.lon + time_ratio * (next_point.lon - prev_point.lon)
            
            # Calculate deviation from expected position
            deviation = self.haversine_distance(
                curr_point.lat, curr_point.lon, expected_lat, expected_lon
            )
            
            curr_point.deviation_score = deviation
            
            if deviation > self.config['distance_threshold']:
                jitter_indices.add(i)
        
        # Algorithm 4: Statistical outlier detection using IQR
        deviations = [p.deviation_score for p in points if p.deviation_score > 0]
        if len(deviations) > 4:
            q1 = np.percentile(deviations, 25)
            q3 = np.percentile(deviations, 75)
            iqr = q3 - q1
            outlier_threshold = q3 + 1.5 * iqr
            
            for i, point in enumerate(points):
                if point.deviation_score > outlier_threshold:
                    jitter_indices.add(i)
        
        return jitter_indices
    
    def smooth_trajectory(self, points: List[GPSPoint], jitter_indices: Set[int]) -> List[GPSPoint]:
        """
        Apply adaptive smoothing to the trajectory while preserving important features.
        
        Time Complexity: O(n)
        Space Complexity: O(n)
        """
        # Filter out jitter points
        clean_points = [p for i, p in enumerate(points) if i not in jitter_indices]
        
        if len(clean_points) < 3:
            return clean_points
        
        # Apply moving average smoothing
        window = self.config['smoothing_window']
        smoothed_points = []
        
        for i, point in enumerate(clean_points):
            # Determine smoothing window bounds
            start_idx = max(0, i - window // 2)
            end_idx = min(len(clean_points), i + window // 2 + 1)
            
            # Calculate weighted average (more weight to closer points)
            total_weight = 0
            weighted_lat = 0
            weighted_lon = 0
            
            for j in range(start_idx, end_idx):
                weight = 1.0 / (1.0 + abs(j - i))  # Inverse distance weighting
                weighted_lat += clean_points[j].lat * weight
                weighted_lon += clean_points[j].lon * weight
                total_weight += weight
            
            # Create smoothed point
            smoothed_point = GPSPoint(
                id=point.id,
                gpstime=point.gpstime,
                lat=weighted_lat / total_weight,
                lon=weighted_lon / total_weight,
                timestamp=point.timestamp,
                speed_kmh=point.speed_kmh,
                acceleration=point.acceleration
            )
            
            smoothed_points.append(smoothed_point)
        
        return smoothed_points
    
    def detect_idling_points(self, points: List[GPSPoint]) -> List[List[GPSPoint]]:
        """
        Optimized idling detection using KD-tree for spatial indexing.
        
        Time Complexity: O(n log n) for building tree + O(n) for queries
        Space Complexity: O(n)
        
        Falls back to O(n²) brute force if scipy is not available.
        """
        if len(points) < self.config['idling_min_points']:
            return []
        
        # Use optimized KD-tree approach if available
        if SCIPY_AVAILABLE:
            return self._detect_idling_points_kdtree(points)
        else:
            return self._detect_idling_points_bruteforce(points)
    
    def _detect_idling_points_kdtree(self, points: List[GPSPoint]) -> List[List[GPSPoint]]:
        """
        Optimized idling detection using KD-tree for O(n log n) complexity.
        
        Time Complexity: O(n log n)
        Space Complexity: O(n)
        """
        idling_clusters = []
        visited = set()
        
        # Build KD-tree for efficient spatial queries - O(n log n)
        coordinates = np.array([[p.lat, p.lon] for p in points])
        tree = KDTree(coordinates)
        
        # Convert radius from meters to approximate degrees
        # Rough approximation: 1 degree ≈ 111km at equator
        radius_deg = self.config['idling_radius'] / 111000
        
        for i, point in enumerate(points):
            if i in visited:
                continue
            
            # Find all points within radius using KD-tree - O(log n) average
            indices = tree.query_ball_point([point.lat, point.lon], radius_deg)
            
            # Filter out already visited points and convert to list
            cluster_indices = [idx for idx in indices if idx not in visited]
            cluster = [points[idx] for idx in cluster_indices]
            
            # Check if cluster meets idling criteria
            if len(cluster) >= self.config['idling_min_points']:
                # Calculate total time span
                cluster.sort(key=lambda p: p.timestamp)
                time_span = (cluster[-1].timestamp - cluster[0].timestamp).total_seconds()
                
                if time_span >= self.config['idling_min_time']:
                    # Mark points as idling
                    for idx in cluster_indices:
                        points[idx].is_idling = True
                        points[idx].cluster_id = len(idling_clusters)
                        visited.add(idx)
                    
                    idling_clusters.append(cluster)
        
        return idling_clusters
    
    def _detect_idling_points_bruteforce(self, points: List[GPSPoint]) -> List[List[GPSPoint]]:
        """
        Fallback brute force idling detection (O(n²)) when scipy is not available.
        
        Time Complexity: O(n²)
        Space Complexity: O(n)
        """
        idling_clusters = []
        visited = set()
        
        for i, point in enumerate(points):
            if i in visited:
                continue
            
            # Find all points within idling radius
            cluster = []
            
            for j, other_point in enumerate(points):
                if j in visited:
                    continue
                
                distance = self.haversine_distance(
                    point.lat, point.lon, other_point.lat, other_point.lon
                )
                
                if distance <= self.config['idling_radius']:
                    cluster.append(other_point)
                    visited.add(j)
            
            # Check if cluster meets idling criteria
            if len(cluster) >= self.config['idling_min_points']:
                # Calculate total time span of cluster
                cluster.sort(key=lambda p: p.timestamp)
                time_span = (cluster[-1].timestamp - cluster[0].timestamp).total_seconds()
                
                if time_span >= self.config['idling_min_time']:
                    # Mark points as idling
                    for p in cluster:
                        p.is_idling = True
                        p.cluster_id = len(idling_clusters)
                    
                    idling_clusters.append(cluster)
        
        return idling_clusters
    
    def process_gps_data(self, raw_data: List[Dict]) -> Dict:
        """
        Main processing pipeline for GPS data.
        
        Time Complexity: O(n log n)
        Space Complexity: O(n)
        """
        print("Processing GPS data...")
        
        # Step 1: Parse and enhance GPS data
        print("Parsing GPS points...")
        points = self.parse_gps_data(raw_data)
        print(f"Parsed {len(points)} GPS points")
        
        # Step 2: Detect jitters using multi-algorithm approach
        print("Detecting jitter points...")
        jitter_indices = self.detect_jitters_multi_algorithm(points)
        
        # Mark jitter points
        for i in jitter_indices:
            points[i].is_jitter = True
        
        print(f"Detected {len(jitter_indices)} jitter points ({len(jitter_indices)/len(points)*100:.1f}%)")
        
        # Step 3: Smooth trajectory
        print("Smoothing trajectory...")
        smoothed_points = self.smooth_trajectory(points, jitter_indices)
        print(f"Smoothed trajectory with {len(smoothed_points)} clean points")
        
        # Step 4: Detect idling points
        print("Detecting idling points...")
        idling_clusters = self.detect_idling_points(smoothed_points)
        total_idling_points = sum(len(cluster) for cluster in idling_clusters)
        print(f"Detected {len(idling_clusters)} idling clusters with {total_idling_points} points")
        
        return {
            'original_points': points,
            'smoothed_points': smoothed_points,
            'jitter_indices': jitter_indices,
            'idling_clusters': idling_clusters,
            'statistics': {
                'total_points': len(points),
                'jitter_points': len(jitter_indices),
                'clean_points': len(smoothed_points),
                'idling_clusters': len(idling_clusters),
                'idling_points': total_idling_points,
                'jitter_percentage': len(jitter_indices) / len(points) * 100,
                'idling_percentage': total_idling_points / len(points) * 100
            }
        }
    
    def create_interactive_map(self, processed_data: Dict, output_file: str = "gps_analysis.html"):
        """
        Create an interactive map visualization using Folium.
        
        Time Complexity: O(n)
        Space Complexity: O(n)
        """
        print("Creating interactive map...")
        
        original_points = processed_data['original_points']
        smoothed_points = processed_data['smoothed_points']
        idling_clusters = processed_data['idling_clusters']
        
        # Calculate map center
        all_lats = [p.lat for p in original_points]
        all_lons = [p.lon for p in original_points]
        center_lat = sum(all_lats) / len(all_lats)
        center_lon = sum(all_lons) / len(all_lons)
        
        # Create base map
        m = folium.Map(
            location=[center_lat, center_lon],
            zoom_start=self.config['map_zoom'],
            tiles='OpenStreetMap'
        )
        
        # Add different tile layers with proper attribution
        folium.TileLayer(
            tiles='Stamen Terrain',
            attr='Map tiles by Stamen Design, under CC BY 3.0. Data by OpenStreetMap, under ODbL.',
            name='Stamen Terrain'
        ).add_to(m)
        folium.TileLayer(
            tiles='CartoDB positron',
            attr='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
            name='CartoDB Positron'
        ).add_to(m)
        
        # Create feature groups for different data types
        original_group = folium.FeatureGroup(name="Original Route (with jitters)")
        smoothed_group = folium.FeatureGroup(name="Smoothed Route")
        jitter_group = folium.FeatureGroup(name="Jitter Points")
        idling_group = folium.FeatureGroup(name="Idling Points")
        
        # Plot original route
        original_coords = [[p.lat, p.lon] for p in original_points]
        folium.PolyLine(
            original_coords,
            color='gray',
            weight=2,
            opacity=0.7,
            popup="Original GPS Route"
        ).add_to(original_group)
        
        # Plot smoothed route
        smoothed_coords = [[p.lat, p.lon] for p in smoothed_points]
        folium.PolyLine(
            smoothed_coords,
            color=self.config['clean_color'],
            weight=4,
            opacity=0.8,
            popup="Smoothed GPS Route"
        ).add_to(smoothed_group)
        
        # Plot jitter points
        for point in original_points:
            if point.is_jitter:
                folium.CircleMarker(
                    location=[point.lat, point.lon],
                    radius=5,
                    color=self.config['jitter_color'],
                    fill=True,
                    popup=f"""
                    <b>Jitter Point</b><br>
                    ID: {point.id}<br>
                    Time: {point.gpstime}<br>
                    Speed: {point.speed_kmh:.1f} km/h<br>
                    Acceleration: {point.acceleration:.1f} m/s²<br>
                    Deviation: {point.deviation_score:.1f} m
                    """
                ).add_to(jitter_group)
        
        # Plot idling clusters
        colors = ['orange', 'purple', 'green', 'pink', 'yellow', 'cyan']
        for i, cluster in enumerate(idling_clusters):
            color = colors[i % len(colors)]
            
            # Calculate cluster center
            cluster_lats = [p.lat for p in cluster]
            cluster_lons = [p.lon for p in cluster]
            cluster_center = [sum(cluster_lats)/len(cluster_lats), sum(cluster_lons)/len(cluster_lons)]
            
            # Add cluster circle
            folium.Circle(
                location=cluster_center,
                radius=self.config['idling_radius'],
                color=color,
                fill=True,
                fillOpacity=0.3,
                popup=f"""
                <b>Idling Cluster {i+1}</b><br>
                Points: {len(cluster)}<br>
                Duration: {(cluster[-1].timestamp - cluster[0].timestamp).total_seconds()/60:.1f} min<br>
                Start: {cluster[0].gpstime}<br>
                End: {cluster[-1].gpstime}
                """
            ).add_to(idling_group)
            
            # Add individual idling points
            for point in cluster:
                folium.CircleMarker(
                    location=[point.lat, point.lon],
                    radius=3,
                    color=color,
                    fill=True,
                    popup=f"Idling Point - Cluster {i+1}"
                ).add_to(idling_group)
        
        # Add feature groups to map
        original_group.add_to(m)
        smoothed_group.add_to(m)
        jitter_group.add_to(m)
        idling_group.add_to(m)
        
        # Add layer control
        folium.LayerControl().add_to(m)
        
        # Add statistics panel
        stats = processed_data['statistics']
        stats_html = f"""
        <div style='position: fixed; 
                    top: 10px; right: 10px; width: 300px; height: 200px; 
                    background-color: white; border:2px solid grey; z-index:9999; 
                    font-size:14px; padding: 10px'>
        <h4>GPS Analysis Statistics</h4>
        <p><b>Total Points:</b> {stats['total_points']}</p>
        <p><b>Jitter Points:</b> {stats['jitter_points']} ({stats['jitter_percentage']:.1f}%)</p>
        <p><b>Clean Points:</b> {stats['clean_points']}</p>
        <p><b>Idling Clusters:</b> {stats['idling_clusters']}</p>
        <p><b>Idling Points:</b> {stats['idling_points']} ({stats['idling_percentage']:.1f}%)</p>
        </div>
        """
        m.get_root().html.add_child(folium.Element(stats_html))
        
        # Save map
        m.save(output_file)
        print(f"Interactive map saved as: {output_file}")
        
        return m

def load_gps_data(file_path: str) -> List[Dict]:
    """Load GPS data from JSON file"""
    with open(file_path, 'r') as f:
        return json.load(f)

def main():
    """Main execution function with comprehensive testing"""
    print("GPS Data Processing and Route Smoothing")
    print("=" * 50)
    
    # Initialize processor with optimal configuration
    processor = OptimalGPSProcessor()
    
    # Process both sample datasets
    datasets = [
        "Problem2_input_gps_data_sample.json",
        "Problem2_input_gps_data_sample_2.json"
    ]
    
    for i, dataset in enumerate(datasets, 1):
        print(f"\nProcessing Dataset {i}: {dataset}")
        print("-" * 40)
        
        try:
            # Load data
            raw_data = load_gps_data(dataset)
            print(f"Loaded {len(raw_data)} GPS points")
            
            # Process data
            processed_data = processor.process_gps_data(raw_data)
            
            # Create visualization
            output_file = f"gps_analysis_dataset_{i}.html"
            processor.create_interactive_map(processed_data, output_file)
            
            # Print summary
            stats = processed_data['statistics']
            print(f"\nProcessing Summary:")
            print(f"   - Original points: {stats['total_points']}")
            print(f"   - Jitter points: {stats['jitter_points']} ({stats['jitter_percentage']:.1f}%)")
            print(f"   - Clean points: {stats['clean_points']}")
            print(f"   - Idling clusters: {stats['idling_clusters']}")
            print(f"   - Idling points: {stats['idling_points']} ({stats['idling_percentage']:.1f}%)")
            
        except FileNotFoundError:
            print(f"ERROR: File not found: {dataset}")
        except Exception as e:
            print(f"ERROR: Error processing {dataset}: {e}")
    
    print(f"\nGPS processing complete!")
    print("Open the generated HTML files in your browser to view the interactive maps.")

if __name__ == "__main__":
    main()
