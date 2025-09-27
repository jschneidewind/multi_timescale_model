import numpy as np
import matplotlib.pyplot as plt

from pyKES.reaction_ODE import parse_reactions, solve_ode_system, plot_solution


def main():

    reactions = ['[A] > [B], k1 ; hv1, sigma1',
                 '[B] > [A], k2',
                 '[B] > [O2], k3 ; hv1, sigma1',
                 '[O2] > [X], k4 ; hv1, sigma1']
    
    rate_constants = {
        'k1': 0.661,
        'k2': 1/65.0e-9,
        'k3': 0.145,
        'k4': 0.0028,
    }

    other_multipliers = {
        'hv1': 1.3E+18,
        'sigma1': 1.15E-17
    }   

    initial_conditions = {
        '[A]': 1.0,
    }

    times = np.linspace(0, 400, 1000)

    parsed_reactions, species = parse_reactions(reactions)

    solution = solve_ode_system(parsed_reactions, species, rate_constants, 
                                initial_conditions, times, other_multipliers)

    # Plot results
    plot_solution(species, times, solution, exclude_species= ['[A]', '[X]'])

    plt.show()






if __name__ == '__main__':
    main()



