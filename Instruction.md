# Assignment: AI Optimization Strategies for the Set Cover Problem

## 1. Introduction to the Problem: The "Skills for the Mission" Scenario

Imagine you are a project manager at a tech startup. Your project requires a specific set of skills, which form the **Universe**. You have a list of job applicants, and each applicant possesses a subset of those skills.

**Goal:** Hire the minimum number of people so that, together, they cover every required skill.

This is the **Set Cover Problem**. In the context of Artificial Intelligence, it requires navigating a large search space to find an optimal or near-optimal solution. In this assignment, you will solve it using three distinct AI-related strategies: a simple heuristic, an exhaustive state-space search (DFS), and a nature-inspired metaheuristic (Genetic Algorithm).

### Objective Function

Let $x_i$ be a decision variable where:

- $x_i = 1$ if applicant $i$ is hired
- $x_i = 0$ otherwise

Your objective is to minimize the total cost function $f(S)$:

$$
f(S) = \sum_{i=1}^{n} x_i
$$

Subject to the constraint that every skill in the Universe is represented by at least one selected applicant.

### Collaboration Policy

Students are required to work in pairs for this assignment. Both partners must contribute to the code and the research analysis.

## 2. Technical Requirements

You must provide a single Python file containing the implementations of the following three strategies. For the search-based implementations (Greedy and DFS), you are strictly required to use the `tree_search` template structure provided in Section 3.

### Part A: Algorithmic Implementations

#### 1. The Greedy Heuristic (Baseline)

- **Logic:** Use the `tree_search` function with a priority queue (fringe). The priority should be determined solely by a heuristic function $h(n)$.
- **Heuristic Definition:** For the Set Cover problem, $h(n)$ should estimate the distance to the goal by picking the applicant covering the most remaining missing skills.
- **Goal:** This provides a baseline. It is fast but does not guarantee the absolute minimum solution.

#### 2. Depth-First Search / Backtracking (Exact Search)

- **Logic:** Adapt the `tree_search` function using a LIFO (stack) fringe.
- **Goal:** This is an exact algorithm. It must find the absolute minimum $f(S)$.
- **Requirement:** To make this feasible for larger groups, you should implement pruning. If the current depth of the search (number of people hired) already equals or exceeds the best solution found so far, stop exploring that branch.

#### 3. Genetic Algorithm (Evolutionary Metaheuristic)

- **Logic:** Treat a potential hiring list as a binary chromosome. For example, `1011` means hiring applicants 0, 2, and 3.
- **Components:**
  - **Fitness Function:** Must prioritize valid covers. A chromosome that does not cover all skills should have a very low fitness. Among valid covers, fewer hired people means higher fitness.
  - **Operators:** Implement selection (for example, tournament or roulette), crossover (single-point), and mutation.
- **Goal:** Use evolutionary pressure to find competitive solutions in a stochastic manner.

### Part B: Small-Scale Research

Conduct a performance comparison of the three techniques.

- **Experiment:** Run 300 trials using the `generate_dataset` function provided in the template. Divide your trials into 6 groups of 50 trials each for applicant group sizes of 10, 15, 20, 25, 30, and 35.
- **Metrics:** For each experiment, record:
  - **Running Time:** Execution time in milliseconds
  - **Quality:** The total number of people hired, i.e. the value of $f(S)$; lower is better
- **Reporting:** At the end of your Python file, provide a block comment containing a summary table and a short analysis of the trade-offs between the three methods.

## 3. Submission Format

Your submission must be a single `.py` file. You must implement the Set Cover logic by completing the `Problem` and `Fringe` classes in the template below.

```python
# Partners: [Name 1 & ID 1], [Name 2 & ID 2]
# IT423: Set Cover Optimization Assignment

import abc
import time
import math
import heapq
import random

# --- Constants ---
NUM_TRIALS_PER_GROUP = 50
NUM_SKILLS = 20  # The size of the Universe

def generate_dataset(num_applicants, num_skills):
    universe = set(range(num_skills))
    applicants = []
    for _ in range(num_applicants):
        size = random.randint(1, num_skills // 2)
        skills = set(random.sample(list(universe), size))
        applicants.append(skills)
    all_covered = set().union(*applicants)
    missing = universe - all_covered
    if missing:
        for skill in missing:
            random.choice(applicants).add(skill)
    return universe, applicants

class Node:
    def __init__(self, state, acc_cost, depth, action, predecessor, hval=math.inf):
        self.__state = state  # In Set Cover: The set of skills covered so far
        self.__acc_cost = acc_cost
        self.__depth = depth
        self.__action = action  # The index of the applicant hired
        self.__predecessor = predecessor
        self.__hval = hval  # Heuristic value h(n)

    def get_state(self):
        return self.__state

    def get_acc_cost(self):
        return self.__acc_cost

    def get_depth(self):
        return self.__depth

    def get_action(self):
        return self.__action

    def get_predecessor(self):
        return self.__predecessor

    def get_hval(self):
        return self.__hval

    def set_hval(self, hval):
        self.__hval = hval

    def __lt__(self, other):
        return self.__hval < other.__hval

class Problem:
    def __init__(self, universe, applicants):
        self.__universe = universe
        self.__applicants = applicants

    def get_initial_state(self):
        return frozenset()  # Initial covered skills: empty set

    def test_goal(self, state):
        # NOTE: Your code goes here!
        pass

    def step_cost(self, node):
        return 1  # Each hiring decision increases cost f(S) by 1

    def get_successor(self, state):
        # NOTE: Your code goes here!
        # Should return a list of (applicant_index, new_state)
        pass

    def expand(self, node):
        successors = []
        for (action, result) in self.get_successor(node.get_state()):
            s = Node(
                result,
                node.get_acc_cost() + self.step_cost(node),
                node.get_depth() + 1,
                action,
                node,
            )
            successors.append(s)
        return successors

    def solution(self, node):
        sol = []
        while node is not None and node.get_action() is not None:
            sol.append(node.get_action())
            node = node.get_predecessor()
        return sol

class Fringe(abc.ABC):
    @abc.abstractmethod
    def add(self, node):
        pass

    @abc.abstractmethod
    def pop(self):
        pass

    @abc.abstractmethod
    def empty(self):
        pass

class GreedyFringe(Fringe):
    # Implement using heapq based on heuristic h(n)
    pass

class DFSFringe(Fringe):
    # Implement using a list as a stack (LIFO)
    pass

def tree_search(problem, fringe):
    fringe.add(Node(problem.get_initial_state(), 0, 0, None, None))
    visited = {}
    while not fringe.empty():
        node = fringe.pop()
        state = node.get_state()

        if state in visited and visited[state] <= node.get_acc_cost():
            continue
        visited[state] = node.get_acc_cost()

        if problem.test_goal(state):
            return problem.solution(node)

        fringe.insert_all(problem.expand(node))
    return None

def solve_genetic_algorithm(universe, applicants):
    # Metaheuristic implementation
    pass

# --- Research Execution Logic ---
# Use the constants and the generate_dataset function to run 300 trials.
# Collect averages for time and quality for groups of 10, 15, 20, 25, 30, and 35 applicants.

"""
--- RESEARCH REPORT ---
[A table comparing average time and average quality for the three methods]

| Applicants | Greedy Time | Greedy Quality | DFS Time | DFS Quality | GA Time | GA Quality |
|------------|-------------|----------------|----------|-------------|---------|------------|
| 10         | ...         | ...            | ...      | ...         | ...     | ...        |
| 15         | ...         | ...            | ...      | ...         | ...     | ...        |
| 20         | ...         | ...            | ...      | ...         | ...     | ...        |
| 25         | ...         | ...            | ...      | ...         | ...     | ...        |
| 30         | ...         | ...            | ...      | ...         | ...     | ...        |
| 35         | ...         | ...            | ...      | ...         | ...     | ...        |

[Analysis: Discuss the scalability of DFS vs GA and the accuracy of Greedy]
"""
```

## 4. Assessment Rubric

| Criterion | Excellent (100%) | Proficient (75%) | Developing (50%) | Insufficient (0-25%) | Weight |
|---|---|---|---|---|---:|
| Greedy Heuristic | Logic is flawless; uses `tree_search` template; heuristic $h(n)$ correctly picks max remaining skills. | Correct logic but minor inefficiency in heuristic calculation. | Logic is partially correct; fails to integrate with `tree_search` properly. | Logic is broken or missing. | 10 pts |
| DFS / Backtracking | Finds absolute minimum using `tree_search` with a stack; effectively uses pruning. | Finds absolute minimum but lacks pruning, making it slow on larger $n$. | Search logic is present but fails to find the absolute minimum consistently. | Implementation is missing or non-functional. | 20 pts |
| Genetic Algorithm | Proper implementation of selection, crossover, and mutation; fitness function effectively handles constraints. | GA is functional but produces invalid covers or fitness logic is weak. | Basic GA structure exists but lacks one or more evolutionary operators. | GA is absent or does not evolve solutions. | 20 pts |
| Research Execution | All 300 trials executed; data is clearly separated by applicant group size. | 300 trials executed but data organization is confusing. | Total trial count is significantly less than 300. | No evidence of automated experiments. | 15 pts |
| Research Analysis | Professional table; conclusion accurately identifies the exponential explosion of DFS. | Table provided; conclusion is descriptive but lacks AI insight. | Data is provided but analysis is overly brief. | Report is missing or contains no meaningful data. | 10 pts |
| Code Integrity | Strict adherence to the `tree_search` template and constants; clean, well-commented code. | Template followed; code is readable but lacks comments. | Constants were modified or code is unorganized. | Format ignored; no names included. | 10 pts |
| Self-Assessment 1: Participation (Member 1) | Proactive participation; completed assigned tasks on time; high-quality contribution. | Participated well; completed most tasks; contribution was meaningful. | Late or incomplete tasks; minimal contribution to core logic. | Little to no participation. | 7.5 pts |
| Self-Assessment 2: Participation (Member 2) | Proactive participation; completed assigned tasks on time; high-quality contribution. | Participated well; completed most tasks; contribution was meaningful. | Late or incomplete tasks; minimal contribution to core logic. | Little to no participation. | 7.5 pts |

**Total: 100 Points**
