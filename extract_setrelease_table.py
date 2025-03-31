import pandas as pd
import numpy as np
from scipy.interpolate import Rbf
import numpy as np
import datetime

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
            # find the SETRELEASE DEFAULT block
            if not inside_setrelease and "SETRELEASE" in stripped and "DEFAULT" in stripped:
                inside_setrelease = True
                continue
            # once inside, look for the VALUES start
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
    # Create a list of lists for each row.
    parsed = [line.split() for line in values_lines if line]
    # The header row is the first row; drop the first item and the last (ENDELEV)
    header = parsed[0][1:-1]
    # For every other row, use the first token as the index and the rest as values.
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
    # Convert index to numerical positions.
    x_coords = np.arange(df.shape[0])
    # Convert the column headers to floats.
    y_coords = np.array([float(col) for col in df.columns])
    # Get the z values (surface values) as a 2D numpy array.
    z_values = df.to_numpy().astype(float)
    
    # Create a meshgrid for the coordinates and flatten.
    X, Y = np.meshgrid(x_coords, y_coords, indexing='ij')
    x_flat = X.flatten()
    y_flat = Y.flatten()
    z_flat = z_values.flatten()
    
    # Create the RBF interpolator using the 'gaussian' function.
    rbf_interpolator = Rbf(x_flat, y_flat, z_flat, function='gaussian', epsilon=epsilon)
    
    # Interpolate at an example coordinate.
    new_z = rbf_interpolator(1.5, 605.0)
    print("Interpolated value:", new_z)
    
    # Extract internal parameters.
    # The computed weights are stored in the private attribute '_coefs'.
    weights = getattr(rbf_interpolator, '_coefs', None)
    eps_out = rbf_interpolator.epsilon  # Public attribute.
    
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
    # Convert DataFrame index to numerical row positions.
    x_coords = np.arange(df.shape[0])
    # Convert column headers to floats.
    y_coords = np.array([float(col) for col in df.columns])
    # Get the true z values as a 2D numpy array.
    z_true = df.to_numpy().astype(float)
    
    # Create a meshgrid for the coordinates.
    X, Y = np.meshgrid(x_coords, y_coords, indexing='ij')
    x_flat = X.flatten()
    y_flat = Y.flatten()
    z_true_flat = z_true.flatten()
    
    # Rbf expects separate arrays for each coordinate.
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
          
    Example:
        centers = np.array([[0, 0], [1, 0], [0, 1], [1, 1]])
        weights = np.array([1.0, 2.0, 3.0, 4.0])
        epsilon = 1.0
        # Evaluate at a single point:
        val = four_point_gaussian_rbf(np.array([0.5, 0.5]), centers, weights, epsilon)
    """
    # Ensure x is an array.
    x = np.atleast_2d(x)  # shape: (n_points, d)
    centers = np.asarray(centers)  # shape: (4, d)
    weights = np.asarray(weights)  # shape: (4,)
    
    # Compute the squared Euclidean distance between x and each center.
    # Resulting shape: (n_points, 4)
    diff = x[:, None, :] - centers[None, :, :]
    dist_sq = np.sum(diff**2, axis=-1)
    
    # Compute the Gaussian RBF values for each center.
    gauss = np.exp(-dist_sq / (epsilon**2))
    
    # Weighted sum over the four basis functions.
    result = np.sum(weights * gauss, axis=1)
    
    # If a single point was passed in, return a scalar.
    if result.size == 1:
        return result.item()
    return result



def days_since_start_of_year(date_value):
    """
    Calculates the number of days since the start of the year for a given date.

    Args:
        date_value: A datetime.date object representing the date.

    Returns:
        An integer representing the number of days since the start of the year,
        or None if the input is not a datetime.date object.  Raises ValueError
        if date_value is not a valid date.
    """

    if not isinstance(date_value, datetime.date):
        return None  # Or raise a TypeError if you prefer

    try:
        start_of_year = datetime.date(date_value.year, 1, 1)
        days_difference = (date_value - start_of_year).days
        return days_difference
    except ValueError: #Handles invalid dates like Feb 30
        raise ValueError("Invalid date provided.")


def days_since_start_of_year_from_string(date_string):
    """
    Calculates the number of days since the start of the year for a given date string.

    Args:
        date_string: A string representing the date in mm/dd or mm_dd format.

    Returns:
        An integer representing the number of days since the start of the year,
        or None if the input string is not in the correct format or represents
        an invalid date.
    """
    if not isinstance(date_string, str):
        return None

    try:
        if "/" in date_string:
            month_str, day_str = date_string.split("/")
        elif "_" in date_string:
            month_str, day_str = date_string.split("_")
        else:
            return None  # Invalid format

        month = int(month_str)
        day = int(day_str)

        # Get the current year. We'll use the current year to create the date object
        # for our calculation.
        current_year = datetime.date.today().year

        date_object = datetime.date(current_year, month, day)
        start_of_year = datetime.date(current_year, 1, 1)
        days_difference = (date_object - start_of_year).days
        return days_difference

    except (ValueError, IndexError):  # Handle invalid date values or split errors
        return None




if __name__ == "__main__":
    # file_path = "testData/mmdn6grl_MOEA/params_template.txt"
    
    # # Extract the VALUES lines from the SETRELEASE DEFAULT block.
    # values_lines = extract_values_block(file_path)
    
    # # Create a pandas DataFrame from the extracted lines.
    # df = create_dataframe_from_values(values_lines)
    
    # print("Extracted DataFrame:")
    # print(df)

    # # Fit the Rbf interpolator.
    # rbf_interpolator = optimize_rbf(df, epsilon=1.0)
    
    # # Compute and print the RMSE.
    # rmse = compute_rmse(df, rbf_interpolator)
    # print("RMSE between the original and Rbf predicted values:", rmse)


    centers = np.array([[0, 0], [1, 0], [0, 1], [1, 1]])
    weights = np.array([1.0, 2.0, 3.0, 4.0])
    epsilon = 1.0
    
    # Evaluate for a single point.
    point = np.array([0.5, 0.5])
    rbf_value = four_point_gaussian_rbf(point, centers, weights, epsilon)
    print("RBF value at", point, "=", rbf_value)
    
    # Evaluate for multiple points.
    points = np.array([[0.5, 0.5],
                       [0.2, 0.8],
                       [0.9, 0.1]])
    rbf_values = four_point_gaussian_rbf(points, centers, weights, epsilon)
    print("RBF values for multiple points:\n", rbf_values)

    # Example Usage
    date1 = datetime.date(2024, 3, 15)  # Example date: March 15, 2024
    days = days_since_start_of_year(date1)
    print(f"Days since start of year for {date1}: {days}")  # Output: 74

    # Example Usage:
    date_str1 = "03/15"
    days1 = days_since_start_of_year_from_string(date_str1)
    print(f"Days since start of year for {date_str1}: {days1}")

    date_str2 = "01_01"
    days2 = days_since_start_of_year_from_string(date_str2)
    print(f"Days since start of year for {date_str2}: {days2}")

