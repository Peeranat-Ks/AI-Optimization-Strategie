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

    def heuristic(self, state):
        uncovered = self.__universe - state
        if not uncovered:
            return 0

        best_gain = 0
        for skills in self.__applicants:
            gain = len(skills - state)
            if gain > best_gain:
                best_gain = gain

        if best_gain == 0:
            return math.inf

        return math.ceil(len(uncovered) / best_gain)

    def greedy_cover(self):
        covered = frozenset()
        chosen = []
        unused = set(range(len(self.__applicants)))

        while not self.test_goal(covered) and unused:
            best_index = None
            best_state = covered
            best_gain = -1

            for index in unused:
                candidate_state = covered.union(self.__applicants[index])
                gain = len(candidate_state) - len(covered)
                if gain > best_gain:
                    best_gain = gain
                    best_index = index
                    best_state = frozenset(candidate_state)

            if best_index is None or best_gain <= 0:
                break

            chosen.append(best_index)
            unused.remove(best_index)
            covered = best_state

        return chosen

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
    start_node = Node(problem.get_initial_state(), 0, 0, None, None)
    start_node.set_hval(problem.heuristic(start_node.get_state()))
    fringe.add(start_node)
    visited = {}

    if isinstance(fringe, DFSFringe):
        best_solution = problem.greedy_cover()
        best_depth = len(best_solution)

        while not fringe.empty():
            node = fringe.pop()

            if node.get_depth() >= best_depth:
                continue

            state = node.get_state()

            if state in visited and visited[state] <= node.get_acc_cost():
                continue
            visited[state] = node.get_acc_cost()

            if problem.test_goal(state):
                solution = problem.solution(node)
                if len(solution) < best_depth:
                    best_solution = solution
                    best_depth = len(solution)
                continue

            successors = problem.expand(node)
            successors.sort(key=lambda successor: len(successor.get_state()), reverse=True)
            for successor in successors:
                if successor.get_depth() < best_depth:
                    fringe.add(successor)

        return best_solution

    while not fringe.empty():
        node = fringe.pop()
        state = node.get_state()

        if state in visited and visited[state] <= node.get_acc_cost():
            continue
        visited[state] = node.get_acc_cost()

        if problem.test_goal(state):
            return problem.solution(node)

        successors = problem.expand(node)
        if isinstance(fringe, GreedyFringe):
            for successor in successors:
                successor.set_hval(problem.heuristic(successor.get_state()))
            successors.sort(key=lambda successor: successor.get_hval())

        for successor in successors:
            fringe.add(successor)

    return None

def solve_genetic_algorithm(universe, applicants):
    chromosome_length = len(applicants)
    population_size = min(40, max(20, chromosome_length * 2))
    generations = 60
    mutation_rate = 0.02

    def fitness(chromosome):
        covered_skills = set()
        for i in range(len(chromosome)):
            if chromosome[i] == 1:
                covered_skills.update(applicants[i])
        hired_count = sum(chromosome)
        if covered_skills >= universe:
            return 1000.0 / (1 + hired_count)

        missing = len(universe - covered_skills)
        return 1.0 / (1 + missing * 50 + hired_count)

    def generate_chromosome():
        return [random.randint(0, 1) for _ in range(chromosome_length)]

    def select_parent(population, scores):
        contenders = random.sample(range(len(population)), k=min(3, len(population)))
        winner_index = max(contenders, key=lambda index: scores[index])
        return population[winner_index]

    def crossover(parent1, parent2):
        if chromosome_length < 2:
            return parent1[:], parent2[:]
        point = random.randint(1, chromosome_length - 1)
        child1 = parent1[:point] + parent2[point:]
        child2 = parent2[:point] + parent1[point:]
        return child1, child2

    def mutate(chromosome):
        for i in range(len(chromosome)):
            if random.random() < mutation_rate:
                chromosome[i] = 1 - chromosome[i]

    def repair(chromosome):
        covered_skills = set()
        for i in range(len(chromosome)):
            if chromosome[i] == 1:
                covered_skills.update(applicants[i])
        missing_skills = universe - covered_skills
        for skill in missing_skills:
            for i, skills in enumerate(applicants):
                if skill in skills and chromosome[i] == 0:
                    chromosome[i] = 1
                    break

    # Initialize population
    population = [generate_chromosome() for _ in range(population_size)]

    greedy_seed = [0] * chromosome_length
    for index in Problem(universe, applicants).greedy_cover():
        greedy_seed[index] = 1
    if greedy_seed not in population:
        population[0] = greedy_seed

    for generation in range(generations):
        scores = [fitness(chromosome) for chromosome in population]
        new_population = []
        elite_indices = sorted(range(len(population)), key=lambda index: scores[index], reverse=True)[:2]
        for index in elite_indices:
            new_population.append(population[index][:])

        for _ in range(population_size // 2):
            parent1 = select_parent(population, scores)
            parent2 = select_parent(population, scores)
            child1, child2 = crossover(parent1, parent2)
            mutate(child1)
            mutate(child2)
            repair(child1)
            repair(child2)
            new_population.extend([child1, child2])

        population = new_population[:population_size]

    evaluated_population = [(fitness(chromosome), chromosome) for chromosome in population]
    best_chromosome = max(evaluated_population, key=lambda x: x[0])[1]
    solution = [i for i in range(len(best_chromosome)) if best_chromosome[i] == 1]
    return solution

def experiment(universe, applicants):
    problem = Problem(universe, applicants)

    # Greedy Search
    start_time = time.time()
    greedy_solution = tree_search(problem, GreedyFringe())
    greedy_time = time.time() - start_time
    greedy_quality = len(greedy_solution) if greedy_solution else float('inf')

    # DFS Search
    start_time = time.time()
    dfs_solution = tree_search(problem, DFSFringe())
    dfs_time = time.time() - start_time
    dfs_quality = len(dfs_solution) if dfs_solution else float('inf')

    # Genetic Algorithm
    start_time = time.time()
    ga_solution = solve_genetic_algorithm(universe, applicants)
    ga_time = time.time() - start_time
    ga_quality = len(ga_solution) if ga_solution else float('inf')

    return greedy_time, greedy_quality, dfs_time, dfs_quality, ga_time, ga_quality

    
# --- Research Execution Logic ---
# Use the constants and the generate_dataset function to run 300 trials.
# Collect averages for time and quality for groups of 10, 15, 20, 25, 30, and 35 applicants.

def run_research():
    group_sizes = [10, 15, 20, 25, 30, 35]
    summary = []

    print("Starting research run: 300 trials total across 6 applicant groups.", flush=True)

    for num_applicants in group_sizes:
        print(f"Running group size {num_applicants}...", flush=True)
        greedy_times = []
        greedy_qualities = []
        dfs_times = []
        dfs_qualities = []
        ga_times = []
        ga_qualities = []

        for trial_index in range(NUM_TRIALS_PER_GROUP):
            if trial_index % 10 == 0:
                print(f"  Trial {trial_index + 1}/{NUM_TRIALS_PER_GROUP}", flush=True)

            universe, applicants = generate_dataset(num_applicants, NUM_SKILLS)
            greedy_time, greedy_quality, dfs_time, dfs_quality, ga_time, ga_quality = experiment(universe, applicants)

            greedy_times.append(greedy_time * 1000)
            greedy_qualities.append(greedy_quality)
            dfs_times.append(dfs_time * 1000)
            dfs_qualities.append(dfs_quality)
            ga_times.append(ga_time * 1000)
            ga_qualities.append(ga_quality)

        summary.append(
            (
                num_applicants,
                sum(greedy_times) / len(greedy_times),
                sum(greedy_qualities) / len(greedy_qualities),
                sum(dfs_times) / len(dfs_times),
                sum(dfs_qualities) / len(dfs_qualities),
                sum(ga_times) / len(ga_times),
                sum(ga_qualities) / len(ga_qualities),
            )
        )

    print("Applicants | Greedy Time (ms) | Greedy Quality | DFS Time (ms) | DFS Quality | GA Time (ms) | GA Quality")
    print("-" * 96)
    for row in summary:
        print(
            f"{row[0]:10d} | {row[1]:16.2f} | {row[2]:14.2f} | {row[3]:13.2f} | {row[4]:11.2f} | {row[5]:12.2f} | {row[6]:10.2f}"
        )

    print()
    print('"""')
    print("--- RESEARCH REPORT ---")
    print("[A table comparing average time and average quality for the three methods]")
    print()
    print("| Applicants | Greedy Time (ms) | Greedy Quality | DFS Time (ms) | DFS Quality | GA Time (ms) | GA Quality |")
    print("|------------|------------------|----------------|----------------|-------------|--------------|------------|")
    for row in summary:
        print(
            f"| {row[0]:10d} | {row[1]:16.2f} | {row[2]:14.2f} | {row[3]:14.2f} | {row[4]:11.2f} | {row[5]:12.2f} | {row[6]:10.2f} |"
        )
    print()
    print("[Analysis: DFS is exact but becomes slow as applicant count grows; Greedy is fast but may miss the minimum cover; GA usually scales better than DFS and can find competitive covers, but its quality varies because it is stochastic.]")
    print('"""')


if __name__ == "__main__":
    run_research()

"""
--- RESEARCH REPORT ---
[A table comparing average time and average quality for the three methods]
| Applicants | Greedy Time (ms) | Greedy Quality | DFS Time (ms) | DFS Quality | GA Time (ms) | GA Quality |
|------------|------------------|----------------|----------------|-------------|--------------|------------|
|         10 |             0.76 |           5.18 |           7.23 |        4.78 |        15.34 |       4.82 |
|         15 |             1.40 |           5.12 |          32.39 |        4.50 |        24.49 |       4.64 |
|         20 |             2.00 |           4.46 |          63.07 |        3.98 |        34.70 |       4.26 |
|         25 |             2.65 |           4.04 |          88.26 |        3.72 |        36.32 |       3.90 |
|         30 |             3.07 |           3.78 |         142.37 |        3.54 |        40.81 |       3.80 |
|         35 |             4.15 |           3.66 |         205.15 |        3.40 |        42.22 |       3.74 |

[Analysis: DFS is exact but becomes slow as applicant count grows; Greedy is fast but may miss the minimum cover; 
GA usually scales better than DFS and can find competitive covers, but its quality varies because it is stochastic.]
"""