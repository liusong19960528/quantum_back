# %%
import numpy as np
import scipy.sparse as sp
import os
import sys


def print_progress(current, total, desc="Progress", bar_length=40):
    """Simple progress bar"""
    percent = float(current) / total
    filled_len = int(bar_length * percent)
    bar = "█" * filled_len + "-" * (bar_length - filled_len)
    sys.stdout.write(f"\r{desc}: |{bar}| {current}/{total} ({percent*100:.1f}%)")
    sys.stdout.flush()
    if current == total:
        print()  # newline after completion


def solve_heat_pde(u0, a=0.025):
    n_points = u0.shape[0]

    x = np.linspace(0, 1, n_points, dtype=np.float32)
    dx = x[1] - x[0]

    A = (
        -2 * np.eye(n_points - 2, dtype=np.float32)
        + np.eye(n_points - 2, k=1, dtype=np.float32)
        + np.eye(n_points - 2, k=-1, dtype=np.float32)
    )
    A = a * sp.csc_matrix(A) / dx
    expA = sp.linalg.expm(A)

    ans = []
    ans.append(u0)
    for i in range(n_points - 1):
        temp = np.zeros_like(u0, dtype=np.float32)
        temp[1:-1] = expA.dot(ans[-1][1:-1])
        ans.append(temp)
    u = np.concatenate(ans, axis=0)
    return u


def solve_advection_pde(u0, a=1.0):
    """
    Solve advection equation: ∂u/∂t + c∂u/∂x = 0
    Using upwind finite difference scheme with periodic boundary conditions.
    """
    n_points = u0.shape[0]

    x = np.linspace(0, 1, n_points, dtype=np.float32)
    dx = x[1] - x[0]

    # Time stepping parameters
    t_final = 1.0
    dt = 1 * dx / abs(a) if a != 0 else 0.01
    num_t = int(t_final / dt)

    ans = []
    ans.append(u0)

    # Upwind scheme
    for j in range(num_t):
        u_prev = ans[-1].copy()
        u_new = np.zeros_like(u_prev, dtype=np.float32)

        if a > 0:
            # Backward difference for positive advection
            for i in range(n_points):
                if i == 0:
                    u_new[i] = u_prev[i] - a * dt / dx * (u_prev[i] - u_prev[-1])
                else:
                    u_new[i] = u_prev[i] - a * dt / dx * (u_prev[i] - u_prev[i - 1])
        elif a < 0:
            # Forward difference for negative advection
            for i in range(n_points):
                if i == n_points - 1:
                    u_new[i] = u_prev[i] - a * dt / dx * (u_prev[0] - u_prev[i])
                else:
                    u_new[i] = u_prev[i] - a * dt / dx * (u_prev[i + 1] - u_prev[i])
        else:
            u_new = u_prev

        ans.append(u_new)

    u = np.concatenate(ans, axis=0)
    return u


def solve_burgers_pde(u0, a=0.02):
    """Solve Burgers PDE ∂u/∂t + u∂u/∂x = ν∂²u/∂x² + u0(x,t)"""
    nu = a
    n_points = u0.shape[0]

    x = np.linspace(0, 1, n_points, dtype=np.float32)
    dx = x[1] - x[0]
    t = np.linspace(0, 1, 2 * (n_points - 1) ** 2 + 1, dtype=np.float32)
    dt = t[1] - t[0]

    def rdiffusion_step(u, dx, dt, nu):
        dd = dt / dx
        u_new = np.zeros_like(u)
        for i in range(0, len(u)):
            u_new[i] = u[i] + dd * (
                nu * (u[(i + 1) % len(u)] - 2 * u[i] + u[i - 1]) / dx
                - 0.5 * u[i] * (u[(i + 1) % len(u)] - u[i - 1])
            )
        return u_new

    ans = []
    ans.append(u0)
    for i in range(n_points - 1):
        temp = ans[-1].copy()
        for j in range(2 * (n_points - 1)):
            temp[:-1] = rdiffusion_step(temp[:-1], dx, dt, nu)
            temp[-1] = temp[0]
        ans.append(temp)
    u = np.concatenate(ans, axis=0)
    return u


# %%
def RBF(x1, x2, params):
    """Radial Basis Function kernel."""
    output_scale, lengthscales = params
    diffs = np.expand_dims(x1 / lengthscales, 1) - np.expand_dims(x2 / lengthscales, 0)
    r2 = np.sum(diffs**2, axis=2)  # Calculate squared difference sum
    return output_scale * np.exp(-0.5 * r2)  # Return RBF kernel result


def generate_random_gaussian_field(m, length_scale=0.2):
    """
    Generate random Gaussian field using Gaussian process.

    Args:
        m: Number of output points
        length_scale: Length scale parameter for the RBF kernel

    Returns:
        u_fn: Interpolation function
        u: Sampled values at m points
    """
    N = 1024
    jitter = 1e-10
    gp_params = (1.0, length_scale)

    X = np.linspace(0, 1, N)[:, None]
    K = RBF(
        X, X, gp_params
    )  # RBF is radial basis function (squared exponential kernel)
    L = np.linalg.cholesky(K + jitter * np.eye(N))
    key_train = np.random.randn(N)
    gp_sample = np.dot(L, key_train)

    u_fn = lambda x: np.interp(x, X.flatten(), gp_sample)
    x = np.linspace(0, 1, m)
    u = u_fn(x)

    return u


def generate_random_initial_with_cache(
    num_points, num_train, num_test, cache_file="initial_samples.npz"
):
    """
    Generate random initial conditions with local caching.

    Checks cache keys 'train_u0_{num_points}' and 'test_u0_{num_points}'.

    Args:
        num_points: Points per initial condition
        num_train: Number of training initial conditions
        num_test: Number of testing initial conditions
        cache_file: Cache file path (default: "initial_samples.npz")

    Returns:
        train_u0: Training initial conditions [num_points, num_train]
        test_u0: Testing initial conditions [num_points, num_test]
    """

    # Check if cache file exists
    if os.path.exists(cache_file):
        try:
            # Load cached data
            data = np.load(cache_file)

            # Check for cache entries for given num_points
            train_name = f"train_u0_{num_points}"
            test_name = f"test_u0_{num_points}"
            if train_name in data.files and test_name in data.files:
                cached_train_u0 = data[train_name]
                cached_test_u0 = data[test_name]

                # Check if cached data is sufficient
                if (
                    cached_train_u0.shape[1] >= num_train
                    and cached_test_u0.shape[1] >= num_test
                ):

                    print(
                        f"Loaded random initial conditions ({num_points} points) from cache {cache_file}"
                    )
                    # Slice required amount
                    train_u0 = cached_train_u0[:, :num_train]
                    test_u0 = cached_test_u0[:, :num_test]
                    return train_u0, test_u0
                else:
                    print(
                        f"Insufficient cached data for {num_points} points; generating additional samples..."
                    )
                    # Keep existing data and generate missing portion
                    existing_train = cached_train_u0
                    existing_test = cached_test_u0
                    need_more_train = max(0, num_train - existing_train.shape[1])
                    need_more_test = max(0, num_test - existing_test.shape[1])

                    # Generate missing portion
                    if need_more_train > 0:
                        additional_train = np.zeros((num_points, need_more_train))
                        for i in range(need_more_train):
                            additional_train[:, i] = generate_random_gaussian_field(
                                num_points
                            )
                            print_progress(
                                i + 1,
                                need_more_train,
                                "Add training initial conditions",
                            )
                        existing_train = np.hstack([existing_train, additional_train])
                        train_u0 = existing_train[:, :num_train]
                    else:
                        train_u0 = existing_train[:, :num_train]

                    if need_more_test > 0:
                        additional_test = np.zeros((num_points, need_more_test))
                        for i in range(need_more_test):
                            additional_test[:, i] = generate_random_gaussian_field(
                                num_points
                            )
                            print_progress(
                                i + 1, need_more_test, "Add testing initial conditions"
                            )
                        existing_test = np.hstack([existing_test, additional_test])
                        test_u0 = existing_test[:, :num_test]
                    else:
                        test_u0 = existing_test[:, :num_test]

                    # Save updated data (ensure keys are correct)
                    save_dict = {train_name: existing_train, test_name: existing_test}

                    # Ensure cache directory exists
                    cache_dir = os.path.dirname(cache_file)
                    if cache_dir and not os.path.exists(cache_dir):
                        os.makedirs(cache_dir)
                        print(f"Created cache directory: {cache_dir}")

                    # Preserve other num_points data in existing file
                    if os.path.exists(cache_file):
                        existing_all_data = dict(np.load(cache_file))
                        existing_all_data.update(save_dict)
                        np.savez_compressed(cache_file, **existing_all_data)
                    else:
                        np.savez_compressed(cache_file, **save_dict)

                    print(
                        f"Updated cache file {cache_file} with data for {num_points} points"
                    )
                    return train_u0, test_u0
            else:
                print(f"No cached data for {num_points} points; generating...")
        except Exception as e:
            print(f"Failed to load cache file: {e}; regenerating...")

    # Cache missing or no entry for num_points; generate new initial conditions
    print(f"Generating new random initial conditions for {num_points} points...")
    train_u0 = np.zeros((num_points, num_train))
    test_u0 = np.zeros((num_points, num_test))

    for i in range(num_train):
        train_u0[:, i] = generate_random_gaussian_field(num_points)
        print_progress(i + 1, num_train, "Generating training initial conditions")
    for i in range(num_test):
        test_u0[:, i] = generate_random_gaussian_field(num_points)
        print_progress(i + 1, num_test, "Generating testing initial conditions")

    # Save to cache file
    try:
        train_name = f"train_u0_{num_points}"
        test_name = f"test_u0_{num_points}"

        # Ensure cache directory exists
        cache_dir = os.path.dirname(cache_file)
        if cache_dir and not os.path.exists(cache_dir):
            os.makedirs(cache_dir)
            print(f"Created cache directory: {cache_dir}")

        # Load existing data if file exists
        if os.path.exists(cache_file):
            existing_data = dict(np.load(cache_file))
        else:
            existing_data = {}

        # Add new data (use correct key names)
        existing_data[train_name] = train_u0
        existing_data[test_name] = test_u0

        # Save all data
        np.savez_compressed(cache_file, **existing_data)
        print(
            f"Saved random initial conditions for {num_points} points to cache file {cache_file}"
        )
    except Exception as e:
        print(f"Failed to save cache file: {e}")

    return train_u0, test_u0


def generate_pde_data(u0, equation, n_samples=100, desc="Generating PDE data"):
    if len(u0.shape) == 1:
        n_points = u0.shape[0]
        n_batch = 1
    elif len(u0.shape) == 2:
        n_points, n_batch = u0.shape
    else:
        raise IndexError("u0 has more than two dimensions!")

    x = np.linspace(0, 1, n_points, dtype=np.float32)
    t = np.linspace(0, 1, n_points, dtype=np.float32)
    x_grid, t_grid = np.meshgrid(x, t)
    x_grid = x_grid.flatten()[:, np.newaxis]
    t_grid = t_grid.flatten()[:, np.newaxis]
    trunk = np.concatenate([x_grid, t_grid], axis=1)

    u = equation(u0)
    if n_batch == 1:
        u = u[:, None]

    trunk_input = []
    output = []
    for i in range(n_batch):
        indices = np.random.choice(n_points**2, n_samples, replace=False)
        trunk_input.append(trunk[indices])
        output.append(u[indices, i])
        print_progress(i + 1, n_batch, desc)

    trunk_input = np.vstack(trunk_input)
    branch_input = np.repeat(u0.T, n_samples, axis=0)
    output = np.vstack(output)
    output = output.flatten()[:, None]
    input = np.concatenate([branch_input, trunk_input], axis=1)

    return input, output, trunk_input, branch_input


def save_dataset(
    equation="heat",
    num_train=1000,
    num_test=1000,
    num_points=100,
    train_sample_num=100,
    test_sample_num=1000,
    length_scale=0.2,
    a=1,
):
    # num_train: number of training samples
    # num_test: number of testing samples
    # num_points: number of spatial points
    # train_sample_num: samples per training instance
    # test_sample_num: samples per testing instance
    # length_scale: length scale for Gaussian process

    # Generate random initial conditions: num_train sets, each with num_points
    # Generate random initial conditions: num_test sets, each with num_points
    train_u0, test_u0 = generate_random_initial_with_cache(
        num_points, num_train, num_test, cache_file=f"./data/initial_samples.npz"
    )

    # Exact solution
    if equation == "heat":
        fn = lambda u0: solve_heat_pde(u0, a=a)
    elif equation == "advection":
        fn = lambda u0: solve_advection_pde(u0, a=a)
    elif equation == "burgers":
        fn = lambda u0: solve_burgers_pde(u0, a=a)

    # Generate train/test datasets from initial conditions
    train_input, train_output, train_trunk_input, train_branch_input = (
        generate_pde_data(
            train_u0,
            fn,
            n_samples=train_sample_num,
            desc="Generating training PDE data",
        )
    )
    test_input, test_output, test_trunk_input, test_branch_input = generate_pde_data(
        test_u0, fn, n_samples=test_sample_num, desc="Generating testing PDE data"
    )

    if not os.path.exists(f"./data/{equation}"):
        os.makedirs(f"./data/{equation}")
    np.savez_compressed(
        f"./data/{equation}/{equation}_Operator_dataset_{num_train}_{num_test}_{num_points}_{train_sample_num}_{test_sample_num}.npz",
        train_input=train_input,
        train_output=train_output,
        train_trunk_input=train_trunk_input,
        train_branch_input=train_branch_input,
        test_input=test_input,
        test_output=test_output,
        test_trunk_input=test_trunk_input,
        test_branch_input=test_branch_input,
    )


if __name__ == "__main__":
    equation = "burgers"  # e.g.: "burgers", "heat", "advection"

    # Data generation parameters
    num_train = {num_train}  # number of training samples
    num_test = {num_test}  # number of testing samples
    num_points = {num_points}  # number of spatial points
    train_sample_num = {train_sample_num}  # samples per training instance
    test_sample_num = {test_sample_num}  # samples per testing instance
    length_scale = {length_scale}  # Gaussian process length scale

    a = {a}  # diffusion coefficient

    # Generate selected dataset
    if equation == "burgers":
        print("Generating Burgers equation dataset...")
        save_dataset(
            equation="burgers",
            num_train=num_train,
            num_test=num_test,
            num_points=num_points,
            train_sample_num=train_sample_num,
            test_sample_num=test_sample_num,
            length_scale=length_scale,
            a=a,
        )
        print("Burgers dataset generated successfully!\n")
    elif equation == "heat":
        print("Generating Heat equation dataset...")
        save_dataset(
            equation="heat",
            num_train=num_train,
            num_test=num_test,
            num_points=num_points,
            train_sample_num=train_sample_num,
            test_sample_num=test_sample_num,
            length_scale=length_scale,
            a=a,
        )
        print("Heat dataset generated successfully!\n")
    elif equation == "advection":
        print("Generating Advection equation dataset...")
        save_dataset(
            equation="advection",
            num_train=num_train,
            num_test=num_test,
            num_points=num_points,
            train_sample_num=train_sample_num,
            test_sample_num=test_sample_num,
            length_scale=length_scale,
            a=a,
        )
        print("Advection dataset generated successfully!\n")
