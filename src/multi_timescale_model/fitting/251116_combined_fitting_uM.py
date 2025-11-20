import matplotlib.pyplot as plt
import numpy as np

from pyKES.database.database_experiments import ExperimentalDataset
from pyKES.fitting_ODE import (Fitting_Model, 
                               resolve_experiment_attributes, 
                               square_loss_time_series, 
                               square_loss_time_series_normalized, 
                               objective_function)

from multi_timescale_model.mechanisms import TWO_PHOTON_MECHANISM 


def main():

    dataset = ExperimentalDataset.load_from_hdf5('data/251116_Combined_O2_NMR_Data_uM.h5')

    model = Fitting_Model(TWO_PHOTON_MECHANISM)
                                            
    model.experiments = [dataset.experiments['1.0_average'],
                         dataset.experiments['0.75_average'],
                         dataset.experiments['0.5_average'],
                         dataset.experiments['0.375_average'],
                         dataset.experiments['0.25_average'],
                         (dataset.experiments['js_594'], 0.5)]
    
    model.rate_constants_to_optimize = {'phi1': (1E-7, 1E-5),
                                        'phi2': (0, 1),
                                        'phi3': (0, 1),
                                        'phi4': (0, 1),
                                        'phi5': (0, 1),
                                        'k1': (1E-6, 1E-4)}

    model.fixed_rate_constants = {
        'k2': 1/65.0e-9,   # Fixed based on estimated lifetime EES 2021
        'k3': 1e+5,        # Fast reaction step, fixed
        'k4': 1e+5,        # Fast reaction step, fixed   
    }

    # model.rate_constants_to_optimize = {'phi2': (0, 1),
    #                                     'phi3': (0, 1),
    #                                     'phi4': (0, 1),
    #                                     'phi5': (0, 1)}

    # model.fixed_rate_constants = {
    #     'phi1': 2.99E-6,   # Fixed based on NMR fitting
    #     'k1': 1.27E-5,     # Fixed based on NMR fitting
    #     'k2': 1/65.0e-9,   # Fixed based on estimated lifetime EES 2021
    #     'k3': 1e+5,        # Fast reaction step, fixed
    #     'k4': 1e+5,        # Fast reaction step, fixed   
    # }
    
    model.data_to_be_fitted = {
        '[O2]': {
            'x': 'processed_data/time_s',
            'y': 'processed_data/O2_concentration_uM'
        },
        '[F]': {
            'x': 'processed_data/time_s',
            'y': 'processed_data/[F-cis]_uM'
        },
        '[A-Mono-Trans]' : {
            'x': 'processed_data/time_s',
            'y': 'processed_data/[A-trans]_uM'
        },
        '[A-Mono]' : {
            'x': 'processed_data/time_s',
            'y': 'processed_data/[A-mono]_uM'
        },  
    }

    # model.initial_conditions = {
    #     '[A-Mono]': 'metadata/concentration [uM]', # might need adjustment, since this is not the correct initial concentration for NMR experiments (bit smaller than ideal initial concentration)
    #     '[F]': 'processed_data/[F-cis]_uM_initial',
    #     '[A-Mono-Trans]': 'processed_data/[A-trans]_uM_initial',
    # }
    model.initial_conditions = {
        '[A-Mono]': 10000, # might need adjustment, since this is not the correct initial concentration for NMR experiments (bit smaller than ideal initial concentration)
        '[F]': 'processed_data/[F-cis]_uM_initial',
        '[A-Mono-Trans]': 'processed_data/[A-trans]_uM_initial',
    }
    
    
    
    model.other_multipliers = {
        'hv1': 'metadata/photon_flux',
        'hv2': 'metadata/photon_flux',
        'sigma1': 1.15E-17, # Taken from EES 2021, corresponds to 3000 M^-1 cm^-1
        'sigma2': 1.15E-17, # Taken from EES 2021, corresponds to 3000 M^-1 cm^-1
    }

    model.times = {
        'times': 'processed_data/time_s',
    }

    model.loss_function = square_loss_time_series_normalized

    # print(objective_function(
    #     np.array([0.01, 0.1, 0.1, 0.9]), 
    #     model))


    model.optimize()

    model.visualize_optimization_results()

    plt.show()

    

if __name__ == '__main__':
    main()