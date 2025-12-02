PROBLEM 1: ARITHMETIC EXPRESSION PARSER
======================================

WHAT IT DOES
============
This program evaluates mathematical expressions like "2+3*4" and returns the correct result (14).

FEATURES
========
- Handles +, -, *, / operations
- Supports parentheses like "(2+3)*4"
- Follows proper math order (multiplication before addition)
- Works with spaces in expressions
- Handles negative numbers

HOW TO RUN
==========

Step 1: Install Python
- Windows: Download from python.org
- Mac: Use brew install python3 or download from python.org  
- Linux: Use sudo apt install python3 (Ubuntu) or equivalent

Step 2: Run the program
```
cd "Problem 1"
python solution.py
```

The program will run 523 test cases automatically and show results.

FOLDER STRUCTURE
===============
Problem 1/
├── solution.py          # Main program file
├── README.TXT          # This file
├── sample_input.txt    # Example inputs
└── sample_output.txt   # Expected outputs

DEPENDENCIES
============
- Python 3.6 or higher
- No additional packages needed (uses built-in libraries only)

DETAILED ALGORITHM EXPLANATION
==============================

The solution uses a Recursive Descent Parser, which is an optimal approach for
parsing arithmetic expressions with proper operator precedence.

HOW IT WORKS:
------------

1. PARSING HIERARCHY (Operator Precedence):
   The parser uses three levels of functions that naturally handle precedence:
   
   - parse_expression(): Handles + and - (lowest precedence)
     * Processes addition and subtraction left-to-right
     * Calls parse_term() to get operands
   
   - parse_term(): Handles * and / (higher precedence)
     * Processes multiplication and division left-to-right
     * Calls parse_factor() to get operands
   
   - parse_factor(): Handles numbers and parentheses (highest precedence)
     * Parses individual numbers (including multi-digit)
     * Handles negative numbers (unary minus)
     * Recursively calls parse_expression() for parentheses

2. EXAMPLE EXECUTION:
   Expression: "2+3*4"
   
   Step 1: parse_expression() starts
   Step 2: Calls parse_term() for "2"
   Step 3: parse_term() calls parse_factor() → gets 2
   Step 4: parse_expression() sees '+' operator
   Step 5: Calls parse_term() for "3*4"
   Step 6: parse_term() calls parse_factor() → gets 3
   Step 7: parse_term() sees '*' operator
   Step 8: Calls parse_factor() → gets 4
   Step 9: Calculates 3*4 = 12
   Step 10: parse_expression() calculates 2+12 = 14
   
   Result: 14 (correct order of operations!)

3. PARENTHESES HANDLING:
   Expression: "(2+3)*4"
   
   - parse_expression() calls parse_term()
   - parse_term() calls parse_factor()
   - parse_factor() sees '(' → recursively calls parse_expression()
   - Inner parse_expression() evaluates 2+3 = 5
   - Returns 5 to parse_factor()
   - parse_term() continues with *4
   - Final result: 5*4 = 20

4. NEGATIVE NUMBER HANDLING:
   Expression: "-5+3"
   
   - parse_expression() calls parse_term()
   - parse_term() calls parse_factor()
   - parse_factor() sees '-' → treats as unary minus
   - Recursively calls parse_factor() → gets 5
   - Returns -5
   - parse_expression() calculates -5+3 = -2

5. INTEGER DIVISION:
   - Uses Python's int() truncation: int(7/3) = 2
   - Handles negative division: int(-7/3) = -2 (truncates toward zero)

TIME COMPLEXITY: O(n)
----------------------
- Each character in the expression is processed exactly once
- No backtracking or multiple passes needed
- Recursive calls have constant overhead per character

SPACE COMPLEXITY: O(d) where d = max nesting depth
---------------------------------------------------
- Best case: O(1) for expressions like "2+3*4" (no parentheses)
- Average case: O(log n) for typical expressions
- Worst case: O(n) for deeply nested expressions like "((((1))))"
- Only uses function call stack, no additional data structures

WHY THIS ALGORITHM IS OPTIMAL:
-------------------------------
1. Single-pass parsing: No need to convert to postfix notation
2. Natural precedence: Function hierarchy matches operator precedence
3. Minimal memory: Only uses call stack, no explicit stacks or queues
4. Efficient: Direct evaluation without intermediate representations
5. Clean code: Easy to understand and maintain

TESTING
=======
The program includes 523 test cases covering:
- Basic operations: 2+3, 5*4, 10/2
- Complex expressions: (2+3)*4-1
- Edge cases: negative numbers, spaces
- All tests run automatically when you start the program

AI TOOL USED
============
AI Tool: Cursor AI

AUTHOR
======
Generated for ARIS Infrastructure Internship Evaluation
Language: Python 3.x
Date: November 2025