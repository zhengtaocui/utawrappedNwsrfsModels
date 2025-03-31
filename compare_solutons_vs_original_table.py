import matplotlib.pyplot as plt
import seaborn as sns
import ipywidgets as widgets
from IPython.display import display
import pandas as pd
import numpy as np

def compare_solution_surfaces(df, pareto_solutions):
    """
    Creates an interactive plot comparing the original surface (from the pandas DataFrame)
    and the predicted surface generated from one of the Pareto solutions.
    
    The function uses a dropdown widget to select the solution number.
    Both heatmaps are plotted with the same color range.
    
    Parameters:
       df: pandas.DataFrame
           The original input surface (rows = x-coordinates, columns = y-coordinates).
       pareto_solutions: list
           The list of Pareto-optimal solutions (each with .variables and .objectives).
    """
    # Get the original grid and surface.
    x_coords = np.arange(df.shape[0])
    y_coords = np.array([float(col) for col in df.columns])
    original_surface = df.to_numpy().astype(float)
    
    # Create a finer grid over the original domain for visualization.
    num_points = 50
    x_fine = np.linspace(x_coords.min(), x_coords.max(), num_points)
    y_fine = np.linspace(y_coords.min(), y_coords.max(), num_points)
    X, Y = np.meshgrid(x_fine, y_fine, indexing='ij')
    # Flatten grid to feed into the RBF function.
    grid_points = np.column_stack([X.ravel(), Y.ravel()])

    # Define the update function that plots the comparison
    def update_plot(sol_index):
        # If pareto_solutions is a DataFrame loaded from CSV:
        sol = pareto_solutions.iloc[sol_index]
        # Extract decision variables from the columns.
        centers = np.array([sol["center1_x"], sol["center1_y"],
                            sol["center2_x"], sol["center2_y"],
                            sol["center3_x"], sol["center3_y"],
                            sol["center4_x"], sol["center4_y"]]).reshape((4,2))
        weights = np.array([sol["weight1"], sol["weight2"], sol["weight3"], sol["weight4"]])
        epsilon = sol["epsilon"]
        
        # Compute the predicted surface on the fine grid.
        pred_flat = four_point_gaussian_rbf(grid_points, centers, weights, epsilon)
        predicted_surface = pred_flat.reshape(X.shape)
        
        # Determine common color limits.
        orig_min, orig_max = original_surface.min(), original_surface.max()
        pred_min, pred_max = predicted_surface.min(), predicted_surface.max()
        vmin = min(orig_min, pred_min)
        vmax = max(orig_max, pred_max)
        
        # Plot side-by-side heatmaps.
        fig, axes = plt.subplots(1, 2, figsize=(12, 5))
        sns.heatmap(original_surface, ax=axes[0], cmap="viridis", vmin=vmin, vmax=vmax)
        axes[0].set_title("Original Surface")
        axes[0].set_xlabel("y-coordinate")
        axes[0].set_ylabel("x-coordinate")
        
        sns.heatmap(predicted_surface, ax=axes[1], cmap="viridis", vmin=vmin, vmax=vmax)
        axes[1].set_title(f"Predicted Surface\nSolution {sol_index}")
        axes[1].set_xlabel("y-coordinate")
        axes[1].set_ylabel("x-coordinate")
        plt.tight_layout()
        plt.savefig(f"predicted_surface_{sol_index}.png")
        plt.show()

    # Create an interactive dropdown widget.
    sol_options = list(range(len(pareto_solutions)))
    dropdown = widgets.Dropdown(options=sol_options, description="Solution #")
    widgets.interact(update_plot, sol_index=dropdown)

if __name__ == "__main__":
    # Load the original surface data.
    df = pd.read_csv("original_surface.csv", index_col=0)
    # Load the Pareto solutions.
    pareto_solutions = pd.read_csv('platypus_results.csv')
 
    # Compare the original surface to the predicted surface from a Pareto solution.
    compare_solution_surfaces(df, pareto_solutions)