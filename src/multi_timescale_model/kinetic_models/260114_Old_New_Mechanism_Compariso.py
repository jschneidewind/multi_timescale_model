import numpy as np
import matplotlib.pyplot as plt
import pprint as pp 

from pyKES.reaction_model import Reaction_Model
from pyKES.utilities.calculate_absorption import calculate_excitations_per_second_multi_competing_fast, calculate_excitations_per_second_multi_competing

from multi_timescale_model.mechanisms import TWO_PHOTON_MECHANISM, TWO_PHOTON_MECHANISM_WITH_EXCITED_STATES_NO_HV_FUNCTIONS, TWO_PHOTON_MECHANISM_WITH_EXCITED_STATES 

scaling_factor = 10 # units mM

PHOTON_FLUX = 1.3E18 # photons/cm2/s
#PHOTON_FLUX = 70 * 1.3E18 # photons/cm2/s, multiplied by 70 to obtain similar excitation rates as previous model without hv functions

PATHLENGTH = 1 # cm

A_MONO_EXTINCTION_COEFFICIENT = 2000 # M^-1 cm^-1
B_EXTINCTION_COEFFICIENT = 2000 # M^-1 cm^-1
A_MONO_TRANS_EXTINCTION_COEFFICIENT = 500 # M^-1 cm^-1

other_multipliers_hv_functions = {
        'pathlength': PATHLENGTH,
        'photon_flux': PHOTON_FLUX,
        'concentration_unit': 'mM',
        'A_Mono_extinction_coefficient': A_MONO_EXTINCTION_COEFFICIENT,
        'B_extinction_coefficient': B_EXTINCTION_COEFFICIENT,
        'A_Mono_Trans_extinction_coefficient': A_MONO_TRANS_EXTINCTION_COEFFICIENT,
        'hv_functionA_species_of_interest': '[A-Mono]',
        'hv_functionB_species_of_interest': '[B]',
        'hv_functionA': {
            'function': calculate_excitations_per_second_multi_competing_fast,
            'arguments': {
                'photon_flux': 'photon_flux',
                'concentration_unit': 'concentration_unit',
                'concentration_[A-Mono]': '[A-Mono]',
                'concentration_[B]': '[B]',
                'concentration_[A-Mono-Trans]': '[A-Mono-Trans]',
                'extinction_coefficient_[A-Mono]': 'A_Mono_extinction_coefficient',
                'extinction_coefficient_[B]': 'B_extinction_coefficient',
                'extinction_coefficient_[A-Mono-Trans]': 'A_Mono_Trans_extinction_coefficient',
                'pathlength': 'pathlength',
                'species_of_interest': 'hv_functionA_species_of_interest',
            }
        },
        'hv_functionB': {
            'function': calculate_excitations_per_second_multi_competing_fast,
            'arguments': {
                'photon_flux': 'photon_flux',
                'concentration_unit': 'concentration_unit',
                'concentration_[A-Mono]': '[A-Mono]',
                'concentration_[B]': '[B]',
                'concentration_[A-Mono-Trans]': '[A-Mono-Trans]',
                'extinction_coefficient_[A-Mono]': 'A_Mono_extinction_coefficient',
                'extinction_coefficient_[B]': 'B_extinction_coefficient',
                'extinction_coefficient_[A-Mono-Trans]': 'A_Mono_Trans_extinction_coefficient',
                'pathlength': 'pathlength',
                'species_of_interest': 'hv_functionB_species_of_interest',
            }
        }
    }

# 2025-12-08 rate constants from combined fitting (normalized concentration)
rate_constants_old = {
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

rate_constants_new = {
        'k1': 1,
        'k2': 1.0E9,
        'k3': 1.0E3,
        'k4': 5.0E6 / scaling_factor,
        'k5': 1.8E8 / scaling_factor,
        'k6': 1/65.0E-9,
        'k7': 1.0E9,
        'k8': 9.0E9,
        'k9': 1.0E5,
        'k10': 1.0E5,
        'k11': 3.6E-6,
}

rate_constants_new_with_hv_functions = {
        'k1': 1,
        'k2': 1.0E9,
        'k3': 100 * 1.0E3,
        'k4': 5.0E6 / scaling_factor,
        'k5': 40 * 1.8E8 / scaling_factor,
        'k6': 1/(6500.0 * 1E-9),
        'k7': 1.0E9,
        'k8': 9.0E9,
        'k9': 1.0E5,
        'k10': 1.0E5,
        'k11': 3.6E-6,
}

formatted_dict = {k: f"{v:.2e}" for k, v in rate_constants_new_with_hv_functions.items()}
pp.pprint(formatted_dict)
#pp.pprint(rate_constants_new_with_hv_functions)

other_multipliers = {
        'hv1': 1.3E+18,
        'hv2': 1.3E+18,
        'sigma1': 1.15E-17,
        'sigma2': 1.15E-17,
    }

times = np.linspace(0, 172800, 10000)


initial_conditions = {
        '[A-Mono]': scaling_factor,
    }


def main():

    model_old = Reaction_Model(reaction_network = TWO_PHOTON_MECHANISM,
                           rate_constants = rate_constants_old,
                           initial_conditions = initial_conditions,
                           other_multipliers = other_multipliers,
                           times = times)
    
    model_old.solve_ode()

    model_new = Reaction_Model(reaction_network = TWO_PHOTON_MECHANISM_WITH_EXCITED_STATES_NO_HV_FUNCTIONS,
                           rate_constants = rate_constants_new,
                           initial_conditions = initial_conditions,
                           other_multipliers = other_multipliers,
                           times = times)
    
    model_new.solve_ode()

    model_new_with_hv_functions = Reaction_Model(reaction_network = TWO_PHOTON_MECHANISM_WITH_EXCITED_STATES,
                           rate_constants = rate_constants_new_with_hv_functions,
                           initial_conditions = initial_conditions,
                           other_multipliers = other_multipliers_hv_functions,
                           times = times)
    
    model_new_with_hv_functions.solve_ode()

    fig, ax = plt.subplots()

    #model_old.plot_solution(ax = ax)
    #model_new.plot_solution(ax = ax)
    model_new_with_hv_functions.plot_solution(ax = ax)


    pp.pprint(calculate_excitations_per_second_multi_competing(
        species_of_interest = '[A-Mono]',
        photon_flux = PHOTON_FLUX,
        concentrations = {'[A-Mono]': 10000},
        concentration_unit = 'uM',
        extinction_coefficients = {'[A-Mono]': A_MONO_EXTINCTION_COEFFICIENT},
        pathlength = PATHLENGTH,
        return_full = True
    ))

    print(1.3E+18 * 1.15E-17)





    plt.show()


if __name__ == '__main__':
    main()

