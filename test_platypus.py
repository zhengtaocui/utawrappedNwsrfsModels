from platypus import NSGAII, Problem, Real

# Define the problem
def schaffer(x):
    f1 = x[0]**2
    f2 = (x[0] - 2)**2
    return [f1, f2]

problem = Problem(1, 2)
problem.types[:] = Real(-10, 10)
problem.function = schaffer

# Choose an algorithm
algorithm = NSGAII(problem)

# Run the optimization
algorithm.run(10000)

# Print the results
for solution in algorithm.result:
    print(solution.objectives)