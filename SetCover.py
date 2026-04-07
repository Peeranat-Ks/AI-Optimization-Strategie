# Partners: Peeranat Kongsang 202200292
#           Adelaide Silverline Francis 202300155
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
        # Check if all skills in the universe are covered
        return state >= self.__universe

    def step_cost(self, node):
        return 1  # Each hiring decision increases cost f(S) by 1

    def get_successor(self, state):
        # NOTE: Your code goes here!
        # Should return a list of (applicant_index, new_state)
        successors = []
        for i, skills in enumerate(self.__applicants):
            new_state = state.union(skills)
            successors.append((i, frozenset(new_state)))
        return successors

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
    def __init__(self):
        self.__heap = []

    def add(self, node):
        heapq.heappush(self.__heap, node)

    def pop(self):
        return heapq.heappop(self.__heap)

    def empty(self):
        return len(self.__heap) == 0

class DFSFringe(Fringe):
    # Implement using a list as a stack (LIFO)
    def __init__(self):
        self.__stack = []

    def add(self, node):
        self.__stack.append(node)

    def pop(self):
        return self.__stack.pop()

    def empty(self):
        return len(self.__stack) == 0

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

        for successor in problem.expand(node):
            fringe.add(successor)

    return None

def solve_genetic_algorithm(universe, applicants):
    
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