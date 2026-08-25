"""Part XIV - Coding + SQL practice."""

BLOCKS = [
    ("part", "XIV", "Coding & SQL Practice",
     "Chapters 32\u201333 \u2022 Curated drills, not LeetCode grind. Time-box 25 minutes per problem."),

    ("h1", "Chapter 32 \u2014 Python Coding Problems"),
    ("p", "Patterns to own: **two pointers**, **sliding window**, **hash map counting**, **stack for matching**, "
     "**one-pass with running state**. Most backend rounds at your level draw from exactly these."),

    ("h2", "32.1 The 45-Problem List"),
    ("table",
     ["Topic", "Problems"],
     [
         ["Arrays", "Two Sum \u2022 Best Time to Buy/Sell Stock \u2022 Move Zeroes \u2022 Merge Sorted Arrays \u2022 Product of Array Except Self \u2022 Majority Element"],
         ["Strings", "Valid Anagram \u2022 Valid Palindrome \u2022 Longest Substring Without Repeating \u2022 First Unique Character \u2022 String Compression"],
         ["Dicts/sets", "Intersection of Two Arrays \u2022 Group Anagrams \u2022 Top K Frequent \u2022 Missing Number"],
         ["Stacks/queues", "Valid Parentheses \u2022 Min Stack \u2022 Implement Queue with Two Stacks"],
         ["Linked lists", "Reverse a List \u2022 Detect Cycle \u2022 Merge Two Sorted Lists \u2022 Middle Node"],
         ["Recursion/sorting", "Fibonacci (memoized) \u2022 Binary Search \u2022 Merge Sort \u2022 Permutations of a string"],
         ["Trees", "Max Depth \u2022 Invert Tree \u2022 Level-Order Traversal \u2022 Validate BST"],
         ["Backend-flavored", "LRU Cache (dict + order) \u2022 Rate limiter (sliding window) \u2022 Parse nested JSON to dot-notation keys \u2022 Merge overlapping intervals"],
     ],
     [0.18, 0.82]),

    ("h2", "32.2 Six Worked Examples"),
    ("code", '''# Two Sum - hash map, one pass, O(n)
def two_sum(nums, target):
    seen = {}
    for i, x in enumerate(nums):
        if target - x in seen:
            return [seen[target - x], i]
        seen[x] = i

# Valid Parentheses - stack
def valid(s):
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for ch in s:
        if ch in "([{": stack.append(ch)
        elif not stack or stack.pop() != pairs[ch]: return False
    return not stack

# Longest substring without repeating - sliding window O(n)
def longest(s):
    last, left, best = {}, 0, 0
    for right, ch in enumerate(s):
        if ch in last and last[ch] >= left:
            left = last[ch] + 1
        last[ch] = right
        best = max(best, right - left + 1)
    return best

# LRU cache - OrderedDict, O(1) ops
from collections import OrderedDict
class LRUCache:
    def __init__(self, cap): self.cap, self.d = cap, OrderedDict()
    def get(self, k):
        if k not in self.d: return -1
        self.d.move_to_end(k); return self.d[k]
    def put(self, k, v):
        if k in self.d: self.d.move_to_end(k)
        self.d[k] = v
        if len(self.d) > self.cap: self.d.popitem(last=False)

# Merge overlapping intervals - sort by start
def merge(intervals):
    out = []
    for start, end in sorted(intervals):
        if out and start <= out[-1][1]:
            out[-1][1] = max(out[-1][1], end)
        else:
            out.append([start, end])
    return out

# Top K frequent - Counter
from collections import Counter
def top_k(nums, k):
    return [x for x, _ in Counter(nums).most_common(k)]'''),
    ("box", "Remember this",
     "Say the brute force, then the pattern that improves it, then code the better one while narrating edge cases "
     "(empty input, duplicates, negatives). Interviewers grade the narration as much as the code.", "tip"),

    ("h1", "Chapter 33 \u2014 SQL Practice Problems"),
    ("p", "Work these on any MySQL/Postgres instance. Solutions below for the highest-yield ones."),

    ("h2", "33.1 Problem Set"),
    ("table",
     ["#", "Problem", "Key tool"],
     [
         ["1", "Second highest salary", "LIMIT/OFFSET or MAX below top"],
         ["2", "Nth highest salary", "DENSE_RANK or LIMIT/OFFSET"],
         ["3", "Duplicate emails", "GROUP BY + HAVING COUNT>1"],
         ["4", "Delete duplicates keeping lowest id", "Self-join / CTE + ROW_NUMBER"],
         ["5", "Employees earning more than their manager", "Self-join"],
         ["6", "Customers who never ordered", "LEFT JOIN + NULL / NOT EXISTS"],
         ["7", "Top 3 salaries per department", "DENSE_RANK OVER (PARTITION BY dept)"],
         ["8", "Running total of payments per user", "SUM OVER (PARTITION ... ORDER BY)"],
         ["9", "Day-over-day revenue change", "LAG()"],
         ["10", "Users active 3 consecutive days", "ROW_NUMBER date-gap trick"],
         ["11", "Monthly active users", "DATE_TRUNC + COUNT DISTINCT"],
         ["12", "Count orders per status per day", "GROUP BY 1,2"],
         ["13", "Departments with >5 employees", "GROUP BY + HAVING"],
         ["14", "Latest login per user", "MAX(login) GROUP BY or ROW_NUMBER"],
         ["15", "Median salary", "ROW_NUMBER + COUNT"],
         ["16", "Attendance streaks per employee", "Islands & gaps (date - row_number)"],
         ["17", "Leads converted within 7 days", "JOIN + date arithmetic"],
         ["18", "Revenue per tenant excluding test tenants", "WHERE + GROUP BY"],
         ["19", "First message per conversation", "ROW_NUMBER=1"],
         ["20", "Fill missing dates with zero counts", "Calendar CTE + LEFT JOIN"],
     ],
     [0.06, 0.6, 0.34]),

    ("h2", "33.2 Key Solutions"),
    ("code", '''-- 2. Nth highest salary (portable)
SELECT DISTINCT salary FROM employees
ORDER BY salary DESC LIMIT 1 OFFSET :n - 1;

WITH ranked AS (
  SELECT salary, DENSE_RANK() OVER (ORDER BY salary DESC) r
  FROM employees
)
SELECT salary FROM ranked WHERE r = :n;

-- 4. Delete duplicates keeping lowest id
DELETE e1 FROM employees e1
JOIN employees e2
  ON e1.email = e2.email AND e1.id > e2.id;

-- 7. Top 3 salaries per department
WITH ranked AS (
  SELECT dept_id, name, salary,
         DENSE_RANK() OVER (PARTITION BY dept_id ORDER BY salary DESC) r
  FROM employees
)
SELECT * FROM ranked WHERE r <= 3;

-- 8. Running total
SELECT user_id, paid_at, amount,
       SUM(amount) OVER (PARTITION BY user_id ORDER BY paid_at) AS running_total
FROM payments;

-- 9. Day-over-day revenue
SELECT day, revenue,
       revenue - LAG(revenue) OVER (ORDER BY day) AS delta
FROM daily_revenue;

-- 16. Attendance streaks (islands & gaps)
WITH grouped AS (
  SELECT employee_id, check_date,
         check_date - INTERVAL ROW_NUMBER() OVER
           (PARTITION BY employee_id ORDER BY check_date) DAY AS grp
  FROM attendance_daily
)
SELECT employee_id, MIN(check_date), MAX(check_date), COUNT(*) AS streak
FROM grouped GROUP BY employee_id, grp HAVING COUNT(*) >= 3;'''),
    ("pb",),
]
