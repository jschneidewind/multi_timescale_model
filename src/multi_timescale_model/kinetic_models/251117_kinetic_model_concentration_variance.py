import numpy as np
import matplotlib.pyplot as plt

from pyKES.reaction_ODE import parse_reactions, solve_ode_system, plot_solution
from pyKES.database.database_experiments import ExperimentalDataset

from multi_timescale_model.mechanisms import TWO_PHOTON_MECHANISM 

# 2025-09-11 11:46 rate constants optimized based on NMR data
rate_constants_1 = {
        'phi1': 2.99E-6,
        'phi2': 0.27,
        'phi3': 0.35,
        'phi4': 0.28,
        'phi5': 0.72, 
        'k1': 1.27E-5,
        'k2': 1/65.0e-9,
        'k3': 1e+5,
        'k4': 1e+5,
    }

# 2025-09-11 12:17 rate constants based on O2 data (with phi1 and k1 fixed from NMR)
rate_constants_2 = {
        'phi1': 2.99E-6,
        'phi2': 2.76E-3,
        'phi3': 7.95E-2,
        'phi4': 6.231E-1,
        'phi5': 5.839E-1, 
        'k1': 1.27E-5,
        'k2': 1/65.0e-9,
        'k3': 1e+5,
        'k4': 1e+5,
    }

# 2025-09-11 13:48 rate constants based on NMR data (with bounds based on O2 fitting)
rate_constants_3 = {
        'phi1': 2.87E-6,
        'phi2': 9.61E-3,
        'phi3': 9.98E-2,
        'phi4': 9.9E-1,
        'phi5': 9.9E-1, 
        'k1': 1.43E-5,
        'k2': 1/65.0e-9,
        'k3': 1e+5,
        'k4': 1e+5,
    }


def main():

    scaling_factor = 10000000000

    reactions = ['[A] + [A] > [B], k1',
                 '[B] > [C], k2',
                 '[C] > [D], k3']
    
    rate_constants = {'k1': 1.27E-5 * 1/scaling_factor,
                      'k2': 1.2e-5,
                      'k3': 1.3e-4}



    initial_conditions = {
        '[A]': 1 * scaling_factor,
    }

    times = np.linspace(0, 172800, 10000)

    parsed_reactions, species = parse_reactions(reactions)

    solution = solve_ode_system(parsed_reactions, species, rate_constants, 
                                initial_conditions, times)

    # Plot results

    fig, ax = plt.subplots(figsize=(10, 6))

    plot_solution(species, times, solution, ax = ax)

    plt.show()


if __name__ == '__main__':
    main()

