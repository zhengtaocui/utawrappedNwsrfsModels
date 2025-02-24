import pandas as pd
import numpy as np
from scipy.interpolate import Rbf, RegularGridInterpolator
import datetime
from scipy.optimize import minimize

# Import the Platypus classes
from platypus import NSGAII, Problem, Real

def extract_values_block(file_path):
    """
    Extracts the VALUES block from the SETRELEASE DEFAULT section.
    Looks for the block that starts with "SETRELEASE" and ends with "ENDSETRELEASE".
    Inside that block, returns the lines between "VALUES" and "ENDVALUES".
    """
    values_lines = []
    with open(file_path, "r") as f:
        inside_setrelease = False
        inside_values = False
        for line in f:
            stripped = line.strip()
            if not inside_setrelease and "SETRELEASE" in stripped and "DEFAULT" in stripped:
                inside_setrelease = True
                continue
            if inside_setrelease:
                if stripped.startswith("VALUES"):
                    inside_values = True
                    continue
                if stripped.startswith("ENDVALUES"):
                    inside_values = False
                    break
                if inside_values:
                    values_lines.append(stripped)
    return values_lines

def create_dataframe_from_values(values_lines):
    """
    Creates a DataFrame from the extracted VALUES block.
    Assumes the first line is a header row with extra tokens at beginning and end.
    Uses tokens in positions 1:-1 as column names.
    For subsequent rows, the first token will be used as the index and the rest as values.
    """
    parsed = [line.split() for line in values_lines if line]
    header = parsed[0][1:-1]
    index = []
    data = []
    for row in parsed[1:]:
        index.append(row[0])
        try:
            row_values = [float(item) for item in row[1:]]
        except ValueError:
            row_values = row[1:]
        data.append(row_values)
    df = pd.DataFrame(data, columns=header, index=index)
    return df

def optimize_rbf(df, epsilon=1.0):
    """
    Optimizes the surface using SciPy's Rbf.
    
    Parameters:
      df : pandas.DataFrame
          DataFrame containing the original surface values (with DataFrame index as row labels
          and column headers convertible to float for the second coordinate).
      epsilon : float, optional
          The shape parameter for the Gaussian kernel.
    
    Returns:
      rbf_interpolator : Rbf object
          The fitted Rbf interpolator.
    """
    x_coords = np.arange(df.shape[0])
    y_coords = np.array([float(col) for col in df.columns])
    z_values = df.to_numpy().astype(float)
    X, Y = np.meshgrid(x_coords, y_coords, indexing='ij')
    x_flat = X.flatten()
    y_flat = Y.flatten()
    z_flat = z_values.flatten()
    rbf_interpolator = Rbf(x_flat, y_flat, z_flat, function='gaussian', epsilon=epsilon)
    new_z = rbf_interpolator(1.5, 605.0)
    print("Interpolated value:", new_z)
    weights = getattr(rbf_interpolator, '_coefs', None)
    eps_out = rbf_interpolator.epsilon
    print("Weights (λ):", weights)
    print("Shape parameter (ε):", eps_out)
    return rbf_interpolator

def compute_rmse(df, rbf_interpolator):
    """
    Computes the RMSE between the original values in the DataFrame and the values predicted by the Rbf interpolator.
    
    Parameters:
      df : pandas.DataFrame
          DataFrame containing the original surface values.
      rbf_interpolator : Rbf object
          The fitted Rbf interpolator.
    
    Returns:
      rmse : float
          The root mean square error computed over all grid points.
    """
    x_coords = np.arange(df.shape[0])
    y_coords = np.array([float(col) for col in df.columns])
    z_true = df.to_numpy().astype(float)
    X, Y = np.meshgrid(x_coords, y_coords, indexing='ij')
    x_flat = X.flatten()
    y_flat = Y.flatten()
    z_true_flat = z_true.flatten()
    z_pred = rbf_interpolator(x_flat, y_flat)
    mse = np.mean((z_pred - z_true_flat) ** 2)
    rmse = np.sqrt(mse)
    return rmse

def four_point_gaussian_rbf(x, centers, weights, epsilon):
    """
    Evaluates a 4-point Gaussian Radial Basis Function at the given point(s).

    Parameters:
      x : array_like, shape (d,) or (n_points, d)
          The point(s) at which to evaluate the function.
      centers : array_like, shape (4, d)
          The 4 center points for the Gaussian RBF.
      weights : array_like, shape (4,)
          The weights (λ values) associated with each center.
      epsilon : float
          The shape parameter (ε) for the Gaussian kernel.
          The Gaussian function is defined as exp(-‖x-c‖² / ε²).

    Returns:
      value : float or ndarray
          The RBF function evaluated at x.
    """
    x = np.atleast_2d(x)  # shape: (n_points, d)
    centers = np.asarray(centers)  # shape: (4, d)
    weights = np.asarray(weights)  # shape: (4,)
    diff = x[:, None, :] - centers[None, :, :]
    dist_sq = np.sum(diff**2, axis=-1)
    gauss = np.exp(-dist_sq / (epsilon**2))
    result = np.sum(weights * gauss, axis=1)
    if result.size == 1:
        return result.item()
    return result

def optimize_rbf_params(df, use_platypus=False):
    """
    Existing SciPy-based optimizer.
    For Platypus MOEA, see optimize_rbf_params_platypus.
    """
    # Extract grid from the dataframe domain.
    x_coords = np.arange(df.shape[0])
    y_coords = np.array([float(col) for col in df.columns])
    
    # Create a 10x10 grid over the domain.
    x_grid = np.linspace(x_coords[0], x_coords[-1], 10)
    y_grid = np.linspace(y_coords.min(), y_coords.max(), 10)
    Xg, Yg = np.meshgrid(x_grid, y_grid, indexing='ij')
    grid_points = np.vstack([Xg.ravel(), Yg.ravel()]).T

    # Build an interpolator for the true values.
    true_interp = RegularGridInterpolator(
        (x_coords, y_coords), 
        df.to_numpy(), 
        bounds_error=False, 
        fill_value=None
    )

    def objective(params):
        # Unpack parameters:
        centers = np.array(params[0:8]).reshape((4,2))
        weights = np.array(params[8:12])
        epsilon = params[12]
        # Penalize non-positive epsilon.
        if epsilon <= 0:
            return 1e6
        # Predict RBF values on the grid.
        pred = four_point_gaussian_rbf(grid_points, centers, weights, epsilon)
        # Get true values via interpolation.
        true_values = true_interp(grid_points)
        mse = np.mean((pred - true_values)**2)
        return np.sqrt(mse)

    # Initial guess:
    centers_initial = np.array([
        [x_coords.min(), y_coords.min()],
        [x_coords.max(), y_coords.min()],
        [x_coords.min(), y_coords.max()],
        [x_coords.max(), y_coords.max()]
    ])
    weights_initial = np.full(4, 1.0)
    epsilon_initial = 1.0
    init_params = np.concatenate([centers_initial.flatten(), weights_initial, [epsilon_initial]])

    # Parameter bounds:
    bounds = []
    # For centers: each x coordinate in [min(x), max(x)] and each y coordinate in [min(y), max(y)]
    for i in range(4):
        bounds.append((x_coords.min(), x_coords.max()))
        bounds.append((y_coords.min(), y_coords.max()))
    # For weights: allow a modest range
    for i in range(4):
        bounds.append((-10.0, 10.0))
    # For epsilon:
    bounds.append((1e-3, 10.0))

    res = minimize(objective, init_params, bounds=bounds)
    return res, res.x

def optimize_rbf_params_platypus(df):
    """
    Optimizes the parameters (centers, weights, epsilon) of the four_point_gaussian_rbf function 
    with two objectives:
      - Minimize the root mean square error (RMSE) over a 10x10 grid.
      - Minimize the maximum absolute error over the same grid.
    
    Uses Platypus' NSGA-II multiobjective evolutionary algorithm.
    
    Returns:
        A list of Pareto-optimal solutions.
    """
    x_coords = np.arange(df.shape[0])
    y_coords = np.array([float(col) for col in df.columns])
    x_grid = np.linspace(x_coords[0], x_coords[-1], 10)
    y_grid = np.linspace(y_coords.min(), y_coords.max(), 10)
    Xg, Yg = np.meshgrid(x_grid, y_grid, indexing='ij')
    grid_points = np.vstack([Xg.ravel(), Yg.ravel()]).T

    true_interp = RegularGridInterpolator((x_coords, y_coords),
                                            df.to_numpy(),
                                            bounds_error=False,
                                            fill_value=None)

    problem = Problem(13, 2)
    # Set bounds for centers (8 variables):
    for i in range(4):
        problem.types[2*i] = Real(x_coords.min(), x_coords.max())
        problem.types[2*i+1] = Real(y_coords.min(), y_coords.max())
    # Set bounds for weights (4 variables):
    for i in range(4):
        problem.types[8+i] = Real(-10.0, 10.0)
    # Set bound for epsilon (1 variable):
    problem.types[12] = Real(1e-3, 10.0)

    def evaluation(vars):
        params = list(vars)
        centers = np.array(params[0:8]).reshape((4, 2))
        weights = np.array(params[8:12])
        epsilon = params[12]
        pred = four_point_gaussian_rbf(grid_points, centers, weights, epsilon)
        true_values = true_interp(grid_points)
        errors = np.abs(pred - true_values)
        rmse = np.sqrt(np.mean((pred - true_values)**2))
        max_error = np.max(errors)
        return [rmse, max_error]

    problem.function = evaluation
    algorithm = NSGAII(problem, population_size=100)
    algorithm.run(10000)
    return algorithm.result

def days_since_start_of_year(date_value):
    """
    Calculates the number of days since the start of the year for a given date.
    """
    if not isinstance(date_value, datetime.date):
        return None
    try:
        start_of_year = datetime.date(date_value.year, 1, 1)
        days_difference = (date_value - start_of_year).days
        return round(days_difference/365.25, 3)
    except ValueError:
        raise ValueError("Invalid date provided.")

def days_since_start_of_year_from_string(date_string):
    """
    Calculates the number of days since the start of the year for a given date string.
    """
    if not isinstance(date_string, str):
        return None
    try:
        if "/" in date_string:
            month_str, day_str = date_string.split("/")
        elif "_" in date_string:
            month_str, day_str = date_string.split("_")
        else:
            return None
        month = int(month_str)
        day = int(day_str)
        current_year = datetime.date.today().year
        date_object = datetime.date(current_year, month, day)
        start_of_year = datetime.date(current_year, 1, 1)
        days_difference = (date_object - start_of_year).days
        return round(days_difference/365.25, 3)
    except (ValueError, IndexError):
        return None

def date_from_fraction(fraction):
    """
    Converts a fraction of the year (between 0 and 1) to a mm_dd string format.
    """
    if not isinstance(fraction, (int, float)):
        return None
    if not 0 <= fraction <= 1:
        return None
    current_year = datetime.date.today().year
    try:
        datetime.date(current_year, 2, 29)
        days_in_year = 366
    except ValueError:
        days_in_year = 365
    day_of_year = int(round(fraction * days_in_year))
    if day_of_year == 0:
        day_of_year = 1
    date_object = datetime.date(current_year, 1, 1) + datetime.timedelta(days=day_of_year - 1)
    month = date_object.month
    day = date_object.day
    return f"{month:02}_{day:02}"

if __name__ == "__main__":
    file_path = "./testData/mmdn6grl_MOEA/params_template.txt"
    values_lines = extract_values_block(file_path)
    df = create_dataframe_from_values(values_lines)
    print("Extracted DataFrame:")
    print(df)
    df.to_csv('original_surface.csv')

    centers = np.array([[0, 0], [1, 0], [0, 1], [1, 1]])
    weights = np.array([1.0, 2.0, 3.0, 4.0])
    epsilon = 1.0
    point = np.array([0.5, 0.5])
    rbf_value = four_point_gaussian_rbf(point, centers, weights, epsilon)
    print("RBF value at", point, "=", rbf_value)
    points = np.array([[0.5, 0.5],
                       [0.2, 0.8],
                       [0.9, 0.1]])
    rbf_values = four_point_gaussian_rbf(points, centers, weights, epsilon)
    print("RBF values for multiple points:\n", rbf_values)

    date1 = datetime.date(2024, 3, 15)
    days = days_since_start_of_year(date1)
    print(f"Days since start of year for {date1}: {days}")
    date_str1 = "03/15"
    days1 = days_since_start_of_year_from_string(date_str1)
    print(f"Days since start of year for {date_str1}: {days1}")
    date_str2 = "01_01"
    days2 = days_since_start_of_year_from_string(date_str2)
    print(f"Days since start of year for {date_str2}: {days2}")
    fractions = [0.0, 0.25, 0.5, 0.75, 1.0, 0.365]
    for fraction in fractions:
        date_str = date_from_fraction(fraction)
        print(f"Fraction: {fraction}, Date: {date_str}")

    # Run SciPy optimization (single objective: RMSE)
    opt_res, opt_params = optimize_rbf_params(df)
    print("\nSciPy Optimization Result:")
    print(opt_res)
    opt_centers = np.array(opt_params[0:8]).reshape((4,2))
    opt_weights = np.array(opt_params[8:12])
    opt_epsilon = opt_params[12]
    print("Optimized Centers:\n", opt_centers)
    print("Optimized Weights:\n", opt_weights)
    print("Optimized Epsilon:", opt_epsilon)

    # Run Platypus multiobjective optimization.
    pareto_solutions = optimize_rbf_params_platypus(df)
    data = []
    for sol in pareto_solutions:
        # Extract decision variables and objectives.
        params = list(sol.variables)
        obj = list(sol.objectives)
        row = {
            "center1_x": params[0],
            "center1_y": params[1],
            "center2_x": params[2],
            "center2_y": params[3],
            "center3_x": params[4],
            "center3_y": params[5],
            "center4_x": params[6],
            "center4_y": params[7],
            "weight1": params[8],
            "weight2": params[9],
            "weight3": params[10],
            "weight4": params[11],
            "epsilon": params[12],
            "rmse": obj[0],
            "max_error": obj[1],
        }
        data.append(row)
    
    results_df = pd.DataFrame(data)
    results_df.to_csv("platypus_results.csv", index=False)
    print("Results saved to platypus_results.csv")