import numpy as np
import matplotlib.pyplot as plt

from pyKES.reaction_ODE import parse_reactions, solve_ode_system, plot_solution
from pyKES.database.database_experiments import ExperimentalDataset

from multi_timescale_model.mechanisms import TWO_PHOTON_MECHANISM 

scaling_factor = 1

# 2025-12-08 rate constants from combined fitting (normalized concentration)
rate_constants_1 = {
        'phi1': 1.0E-6,
        'phi2': 0.00478 / scaling_factor,
        'phi3': 0.176 / scaling_factor,
        'phi4': 0.069,
        'phi5': 0.84, 
        'k1': 3.6E-6,
        'k2': 1/65.0e-9,
        'k3': 1e+5,
        'k4': 1e+5,
    }



def main():

    reactions = TWO_PHOTON_MECHANISM
    
    rate_constants = rate_constants_1

    other_multipliers = {
        'hv1': 1.3E+18,
        'hv2': 1.3E+18,
        'sigma1': 1.15E-17,
        'sigma2': 1.15E-17,
    }   

    initial_conditions = {
        '[A-Mono]': scaling_factor,
    }

    times = np.linspace(0, 172800, 10000)

    parsed_reactions, species = parse_reactions(reactions)

    solution = solve_ode_system(parsed_reactions, species, rate_constants, 
                                initial_conditions, times, other_multipliers)

    # Plot results

    dataset = ExperimentalDataset.load_from_hdf5('data/250910_NMR_Kinetic_Data.h5')
    data = dataset.experiments['js_594']

    fig, ax = plt.subplots(figsize=(10, 6))

    ax.plot(data.processed_data['time_s'], data.processed_data['[F-cis]_normalized'], '.', label='[F-cis]')
    ax.plot(data.processed_data['time_s'], data.processed_data['[A-trans]_normalized'], '.', label = '[A-trans]')
    ax.plot(data.processed_data['time_s'], data.processed_data['[A-mono]_normalized'], '.', label = '[A-mono]')

    plot_solution(species, times, solution, ax = ax)

    plt.show()


if __name__ == '__main__':
    main()


