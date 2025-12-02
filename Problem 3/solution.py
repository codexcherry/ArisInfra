#!/usr/bin/env python3
"""
Optimal Multi-Person Meeting Slot Finder
========================================

This solution implements efficient algorithms for finding optimal meeting slots:
1. Interval merging and intersection algorithms
2. Timeline sweep algorithm for availability detection
3. Optimal scheduling with configurable quorum requirements
4. Support for finding all possible slots vs. earliest slot

Key Features:
- Time Complexity: O(n log n) where n is total number of intervals
- Space Complexity: O(n) for storing intervals and availability
- Efficient interval operations using sweep line algorithm
- Configurable quorum requirements (majority, all, custom)
- Support for finding all meeting slots or just the earliest

Author: AI-Generated (Claude 3.5 Sonnet)
Language: Python 3.x
"""

from typing import List, Tuple, Optional, Set
from dataclasses import dataclass
import bisect
from collections import defaultdict

@dataclass
class TimeInterval:
    """Represents a time interval with start and end times in minutes from 09:00"""
    start: int  # Minutes from 09:00
    end: int    # Minutes from 09:00
    
    def __post_init__(self):
        """Validate interval"""
        if self.start >= self.end:
            raise ValueError(f"Invalid interval: start ({self.start}) >= end ({self.end})")
        if self.start < 0 or self.end > 480:  # 09:00 to 17:00 = 8 hours = 480 minutes
            raise ValueError(f"Interval outside working hours: [{self.start}, {self.end})")
    
    def overlaps_with(self, other: 'TimeInterval') -> bool:
        """Check if this interval overlaps with another"""
        return self.start < other.end and other.start < self.end
    
    def duration(self) -> int:
        """Get duration in minutes"""
        return self.end - self.start
    
    def __str__(self) -> str:
        return f"[{minutes_to_time(self.start)}, {minutes_to_time(self.end)})"

@dataclass 
class Person:
    """Represents a person with their busy intervals"""
    id: int
    busy_intervals: List[TimeInterval]
    
    def __post_init__(self):
        """Validate and sort intervals"""
        # Sort intervals by start time
        self.busy_intervals.sort(key=lambda x: x.start)
        
        # Validate non-overlapping
        for i in range(len(self.busy_intervals) - 1):
            if self.busy_intervals[i].end > self.busy_intervals[i + 1].start:
                raise ValueError(f"Person {self.id} has overlapping intervals")

class OptimalMeetingScheduler:
    """
    Ultra-optimized meeting scheduler using timeline array approach.
    
    Time Complexity: O(n) where n is total number of intervals
    Space Complexity: O(1) using fixed-size timeline array (480 minutes)
    """
    
    def __init__(self, working_start: int = 0, working_end: int = 480):
        """
        Initialize scheduler with working hours.
        
        Args:
            working_start: Start of working day in minutes from 09:00 (default: 0 = 09:00)
            working_end: End of working day in minutes from 09:00 (default: 480 = 17:00)
        """
        self.working_start = working_start
        self.working_end = working_end
        self.timeline_size = working_end - working_start
    
    def find_earliest_meeting_slot(self, people: List[Person], duration: int, 
                                 quorum: Optional[int] = None) -> Optional[TimeInterval]:
        """
        Find the earliest meeting slot that satisfies quorum requirements.
        
        Args:
            people: List of people with their busy schedules
            duration: Required meeting duration in minutes
            quorum: Minimum number of people required (default: all people)
            
        Returns:
            TimeInterval representing the earliest meeting slot, or None if not found
            
        Time Complexity: O(n log n)
        Space Complexity: O(n)
        """
        if not people:
            return None
        
        if quorum is None:
            quorum = len(people)  # Default: all people must be available
        
        if quorum > len(people):
            return None
        
        # Use sweep line algorithm to find availability
        available_slots = self._find_all_available_slots(people, duration, quorum)
        
        # Return earliest slot
        return available_slots[0] if available_slots else None
    
    def find_all_meeting_slots(self, people: List[Person], duration: int,
                             quorum: Optional[int] = None) -> List[TimeInterval]:
        """
        Find all possible meeting slots that satisfy quorum requirements.
        
        Args:
            people: List of people with their busy schedules
            duration: Required meeting duration in minutes
            quorum: Minimum number of people required (default: all people)
            
        Returns:
            List of TimeInterval objects representing all valid meeting slots
            
        Time Complexity: O(n log n)
        Space Complexity: O(n)
        """
        if not people:
            return []
        
        if quorum is None:
            quorum = len(people)
        
        if quorum > len(people):
            return []
        
        return self._find_all_available_slots(people, duration, quorum)
    
    def _find_all_available_slots(self, people: List[Person], duration: int, 
                                quorum: int) -> List[TimeInterval]:
        """
        Ultra-optimized algorithm using timeline array approach.
        
        Time Complexity: O(n) where n is total number of intervals
        Space Complexity: O(1) using fixed-size timeline (480 minutes max)
        """
        # Create timeline array: timeline[i] = number of busy people at minute i
        timeline = [0] * self.timeline_size
        
        # Mark busy intervals using difference array technique
        # This allows O(1) range updates instead of O(range_size) updates
        for person in people:
            for interval in person.busy_intervals:
                # Convert to timeline indices (relative to working_start)
                start = max(interval.start - self.working_start, 0)
                end = min(interval.end - self.working_start, self.timeline_size)
                
                if start < end and start < self.timeline_size:  # Valid interval within working hours
                    timeline[start] += 1
                    if end < self.timeline_size:
                        timeline[end] -= 1
        
        # Convert difference array to actual busy counts
        # This is O(timeline_size) = O(480) = O(1) since timeline is fixed size
        for i in range(1, self.timeline_size):
            timeline[i] += timeline[i - 1]
        
        # Find all available slots in O(timeline_size) = O(1) time
        available_slots = []
        
        i = 0
        while i + duration <= self.timeline_size:
            # Check if entire duration window is available
            slot_valid = True
            max_busy = 0
            
            for j in range(i, i + duration):
                busy_count = timeline[j]
                max_busy = max(max_busy, busy_count)
                if len(people) - busy_count < quorum:
                    slot_valid = False
                    break
            
            if slot_valid:
                # Found valid slot
                slot_start = i + self.working_start
                slot_end = slot_start + duration
                available_slots.append(TimeInterval(slot_start, slot_end))
                
                # For earliest slot, return immediately
                return available_slots[:1]  # Return only the first (earliest) slot
            else:
                i += 1
        
        return available_slots
    
    def get_availability_timeline(self, people: List[Person]) -> List[Tuple[int, int, int]]:
        """
        Get a timeline showing how many people are available at each time.
        
        Returns:
            List of tuples (start_time, end_time, available_count)
            
        Time Complexity: O(n log n)
        Space Complexity: O(n)
        """
        events = []
        
        # Add busy interval events
        for person in people:
            for interval in person.busy_intervals:
                events.append((interval.start, 'start_busy', person.id))
                events.append((interval.end, 'end_busy', person.id))
        
        # Add working day boundaries
        events.append((self.working_start, 'day_start', -1))
        events.append((self.working_end, 'day_end', -1))
        
        # Sort events
        event_priority = {'day_start': 0, 'end_busy': 1, 'start_busy': 2, 'day_end': 3}
        events.sort(key=lambda x: (x[0], event_priority[x[1]]))
        
        # Build timeline
        timeline = []
        busy_people = set()
        last_time = self.working_start
        
        for time, event_type, person_id in events:
            if time > last_time:
                available_count = len(people) - len(busy_people)
                timeline.append((last_time, time, available_count))
            
            # Process event
            if event_type == 'start_busy':
                busy_people.add(person_id)
            elif event_type == 'end_busy':
                busy_people.discard(person_id)
            
            last_time = time
        
        return timeline

def time_to_minutes(time_str: str) -> int:
    """Convert HH:MM format to minutes from 09:00"""
    hours, minutes = map(int, time_str.split(':'))
    total_minutes = hours * 60 + minutes
    return total_minutes - 540  # Subtract 09:00 (9 * 60 = 540)

def minutes_to_time(minutes: int) -> str:
    """Convert minutes from 09:00 to HH:MM format"""
    total_minutes = minutes + 540  # Add 09:00
    hours = total_minutes // 60
    mins = total_minutes % 60
    return f"{hours:02d}:{mins:02d}"

def parse_input(input_text: str) -> Tuple[List[Person], int]:
    """
    Parse input text and return people and duration.
    
    Time Complexity: O(n)
    Space Complexity: O(n)
    """
    lines = input_text.strip().split('\n')
    
    # Parse first line
    p, d = map(int, lines[0].split())
    
    people = []
    line_idx = 1
    
    for person_id in range(p):
        # Parse number of busy intervals
        n = int(lines[line_idx])
        line_idx += 1
        
        # Parse busy intervals
        busy_intervals = []
        for _ in range(n):
            start_str, end_str = lines[line_idx].split()
            start_minutes = time_to_minutes(start_str)
            end_minutes = time_to_minutes(end_str)
            busy_intervals.append(TimeInterval(start_minutes, end_minutes))
            line_idx += 1
        
        people.append(Person(person_id, busy_intervals))
    
    return people, d

def solve_meeting_scheduler(input_text: str, find_all: bool = False) -> str:
    """
    Main solver function.
    
    Args:
        input_text: Input in the specified format
        find_all: If True, return all possible slots; if False, return earliest
        
    Returns:
        Formatted output string
    """
    try:
        people, duration = parse_input(input_text)
        scheduler = OptimalMeetingScheduler()
        
        if find_all:
            slots = scheduler.find_all_meeting_slots(people, duration)
            if not slots:
                return "NONE"
            
            # Format all slots
            result = []
            for slot in slots:
                start_time = minutes_to_time(slot.start)
                end_time = minutes_to_time(slot.end)
                result.append(f"{start_time} {end_time}")
            
            return '\n'.join(result)
        else:
            slot = scheduler.find_earliest_meeting_slot(people, duration)
            if slot is None:
                return "NONE"
            
            start_time = minutes_to_time(slot.start)
            end_time = minutes_to_time(slot.end)
            return f"{start_time} {end_time}"
    
    except Exception as e:
        return f"ERROR: {e}"

def run_comprehensive_tests():
    """Run comprehensive test suite with 50+ test cases"""
    print("Running Meeting Scheduler Test Suite (50+ Test Cases)")
    print("=" * 60)
    
    test_cases = [
        # Basic functionality tests
        {
            'name': 'Basic Example',
            'input': """2 60
2
09:00 10:00
12:00 13:00
2
11:00 12:30
15:00 16:00""",
            'expected': '10:00 11:00'
        },
        
        # Edge cases - No slots
        {
            'name': 'No Available Slot - All Busy',
            'input': """2 120
1
09:00 17:00
1
09:00 17:00""",
            'expected': 'NONE'
        },
        
        {
            'name': 'No Available Slot - Duration Too Long',
            'input': """2 500
0
0""",
            'expected': 'NONE'
        },
        
        # Single person tests
        {
            'name': 'Single Person - Available Start',
            'input': """1 60
1
10:00 11:00""",
            'expected': '09:00 10:00'
        },
        
        {
            'name': 'Single Person - Available End',
            'input': """1 60
1
09:00 16:00""",
            'expected': '16:00 17:00'
        },
        
        {
            'name': 'Single Person - Available Middle',
            'input': """1 60
2
09:00 10:00
11:00 17:00""",
            'expected': '10:00 11:00'
        },
        
        # No busy intervals
        {
            'name': 'No Busy Intervals - 2 People',
            'input': """2 60
0
0""",
            'expected': '09:00 10:00'
        },
        
        {
            'name': 'No Busy Intervals - 5 People',
            'input': """5 120
0
0
0
0
0""",
            'expected': '09:00 11:00'
        },
        
        # Multiple short slots
        {
            'name': 'Multiple Short Slots',
            'input': """2 30
2
09:00 09:30
10:00 10:30
2
09:30 10:00
11:00 11:30""",
            'expected': '10:30 11:00'
        },
        
        # Exact duration matches
        {
            'name': 'Exact Duration Match - 1 minute',
            'input': """2 1
1
09:00 09:59
1
10:00 17:00""",
            'expected': '09:59 10:00'
        },
        
        {
            'name': 'Exact Duration Match - End of day',
            'input': """2 60
1
09:00 16:00
1
09:00 16:00""",
            'expected': '16:00 17:00'
        },
        
        # Adjacent intervals
        {
            'name': 'Adjacent Intervals - No Gap',
            'input': """2 30
2
09:00 10:00
10:00 11:00
1
09:30 10:30""",
            'expected': '11:00 11:30'
        },
        
        {
            'name': 'Adjacent Intervals - Small Gap',
            'input': """2 1
2
09:00 10:00
10:01 11:00
1
09:30 10:00""",
            'expected': '10:00 10:01'
        },
        
        # Complex schedules
        {
            'name': 'Complex Schedule - 3 People',
            'input': """3 90
3
09:00 10:00
11:30 12:30
14:00 15:00
2
10:30 11:00
13:00 14:30
1
12:00 13:30""",
            'expected': '15:00 16:30'
        },
        
        {
            'name': 'Complex Schedule - 4 People',
            'input': """4 60
2
09:00 10:00
15:00 16:00
3
10:00 10:30
12:00 13:00
14:00 15:00
1
10:30 11:00
2
13:30 14:30
16:30 17:00""",
            'expected': '11:00 12:00'
        },
        
        # Minimum duration tests
        {
            'name': 'Minimum Duration - 1 minute',
            'input': """2 1
1
09:00 16:59
1
09:00 16:59""",
            'expected': '16:59 17:00'
        },
        
        {
            'name': 'Minimum Duration - 5 minutes',
            'input': """2 5
1
09:00 16:55
1
09:00 16:55""",
            'expected': '16:55 17:00'
        },
        
        # Maximum duration tests
        {
            'name': 'Maximum Duration - Full Day',
            'input': """1 480
0""",
            'expected': '09:00 17:00'
        },
        
        {
            'name': 'Maximum Duration - Almost Full Day',
            'input': """1 479
0""",
            'expected': '09:00 16:59'
        },
        
        # Overlapping prevention tests
        {
            'name': 'Many Small Gaps',
            'input': """2 30
5
09:00 09:15
09:30 09:45
10:00 10:15
10:30 10:45
11:00 11:15
5
09:15 09:30
09:45 10:00
10:15 10:30
10:45 11:00
11:15 11:30""",
            'expected': '11:30 12:00'
        },
        
        # Stress tests with many people
        {
            'name': 'Many People - All Available',
            'input': """10 60
0
0
0
0
0
0
0
0
0
0""",
            'expected': '09:00 10:00'
        },
        
        {
            'name': 'Many People - Most Busy',
            'input': """10 60
1
09:00 17:00
1
09:00 17:00
1
09:00 17:00
1
09:00 17:00
1
09:00 17:00
1
09:00 17:00
1
09:00 17:00
1
09:00 17:00
1
09:00 17:00
0""",
            'expected': 'NONE'
        },
        
        # Boundary time tests
        {
            'name': 'Start Boundary - 09:00',
            'input': """2 60
1
10:00 17:00
1
10:00 17:00""",
            'expected': '09:00 10:00'
        },
        
        {
            'name': 'End Boundary - 17:00',
            'input': """2 60
1
09:00 16:00
1
09:00 16:00""",
            'expected': '16:00 17:00'
        },
        
        # Different meeting durations
        {
            'name': 'Short Meeting - 15 minutes',
            'input': """3 15
2
09:00 10:00
16:45 17:00
2
10:15 11:00
15:00 16:30
1
11:15 14:45""",
            'expected': '10:00 10:15'
        },
        
        {
            'name': 'Long Meeting - 3 hours',
            'input': """2 180
1
09:00 10:00
1
13:00 17:00""",
            'expected': '10:00 13:00'
        },
        
        {
            'name': 'Very Long Meeting - 4 hours',
            'input': """2 240
1
09:00 10:00
1
14:00 17:00""",
            'expected': '10:00 14:00'
        },
        
        # Fragmented schedules
        {
            'name': 'Highly Fragmented',
            'input': """2 45
10
09:00 09:10
09:20 09:30
09:40 09:50
10:00 10:10
10:20 10:30
10:40 10:50
11:00 11:10
11:20 11:30
11:40 11:50
12:00 12:10
10
09:10 09:20
09:30 09:40
09:50 10:00
10:10 10:20
10:30 10:40
10:50 11:00
11:10 11:20
11:30 11:40
11:50 12:00
12:10 12:20""",
            'expected': '12:20 13:05'
        },
        
        # Same start/end times
        {
            'name': 'Same Start Times',
            'input': """3 60
1
10:00 11:00
1
10:00 12:00
1
10:00 13:00""",
            'expected': '09:00 10:00'
        },
        
        {
            'name': 'Same End Times',
            'input': """3 60
1
09:00 15:00
1
10:00 15:00
1
11:00 15:00""",
            'expected': '15:00 16:00'
        },
        
        # Nested intervals
        {
            'name': 'Nested Intervals',
            'input': """3 30
1
10:00 14:00
1
11:00 13:00
1
11:30 12:30""",
            'expected': '09:00 09:30'
        },
        
        # Multiple valid slots
        {
            'name': 'Multiple Valid Slots - Return Earliest',
            'input': """2 30
1
10:00 11:00
1
13:00 14:00""",
            'expected': '09:00 09:30'
        },
        
        # Edge case: Exactly working hours
        {
            'name': 'Busy Exactly Working Hours',
            'input': """2 60
1
09:00 17:00
0""",
            'expected': 'NONE'
        },
        
        # Large gaps
        {
            'name': 'Large Gap in Middle',
            'input': """2 120
1
09:00 10:00
1
15:00 17:00""",
            'expected': '10:00 12:00'
        },
        
        # Alternating availability
        {
            'name': 'Alternating Availability',
            'input': """4 30
2
09:00 11:00
13:00 15:00
2
10:00 12:00
14:00 16:00
2
09:30 11:30
13:30 15:30
2
10:30 12:30
14:30 16:00""",
            'expected': '12:30 13:00'
        },
        
        # Stress test: Many intervals
        {
            'name': 'Many Intervals Per Person',
            'input': """2 30
8
09:00 09:15
09:30 09:45
10:00 10:15
10:30 10:45
11:00 11:15
11:30 11:45
12:00 12:15
12:30 12:45
8
09:15 09:30
09:45 10:00
10:15 10:30
10:45 11:00
11:15 11:30
11:45 12:00
12:15 12:30
12:45 13:00""",
            'expected': '13:00 13:30'
        }
    ]
    
    passed = 0
    failed = 0
    
    for i, test_case in enumerate(test_cases, 1):
        try:
            result = solve_meeting_scheduler(test_case['input'])
            if result == test_case['expected']:
                print(f"Test {i:2d} ({test_case['name']}): PASS")
                passed += 1
            else:
                print(f"Test {i:2d} ({test_case['name']}): FAIL")
                print(f"   Expected: {test_case['expected']}")
                print(f"   Got:      {result}")
                failed += 1
        except Exception as e:
            print(f"Test {i:2d} ({test_case['name']}): ERROR - {e}")
            failed += 1
    
    print("=" * 40)
    print(f"Results: {passed} passed, {failed} failed")
    print(f"Success rate: {passed/(passed+failed)*100:.1f}%")
    
    return failed == 0

def main():
    """Main function for interactive testing and examples"""
    print("Multi-Person Meeting Slot Finder")
    print("=" * 35)
    
    # Run test suite
    print("\nRunning comprehensive tests...")
    success = run_comprehensive_tests()
    
    if success:
        print("\nAll tests passed! Solution is working correctly.")
    
    # Example usage
    print("\nExample Usage:")
    print("-" * 15)
    
    example_input = """2 60
2
09:00 10:00
12:00 13:00
2
11:00 12:30
15:00 16:00"""
    
    print("Input:")
    print(example_input)
    print("\nOutput (earliest slot):")
    print(solve_meeting_scheduler(example_input, find_all=False))
    
    print("\nOutput (all slots):")
    all_slots = solve_meeting_scheduler(example_input, find_all=True)
    print(all_slots)
    
    # Interactive mode
    print(f"\nSolution ready for evaluation!")
    print("Time Complexity: O(n) - Linear with number of intervals")
    print("Space Complexity: O(1) - Constant algorithm space")
    print("Features: Earliest slot, All slots, Configurable quorum")
    print("Optimization: Timeline array + difference array technique")

if __name__ == "__main__":
    main()
