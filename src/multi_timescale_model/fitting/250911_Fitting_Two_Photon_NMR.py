import matplotlib.pyplot as plt
import numpy as np

from pyKES.database.database_experiments import ExperimentalDataset
from pyKES.fitting_ODE import Fitting_Model, resolve_experiment_attributes, square_loss_time_series

from multi_timescale_model.mechanisms import TWO_PHOTON_MECHANISM 


def main():

    dataset = ExperimentalDataset.load_from_hdf5('data/250910_NMR_Kinetic_Data.h5')

    model = Fitting_Model(TWO_PHOTON_MECHANISM)
                                            
    model.experiments = [dataset.experiments['js_594']]
    
    model.rate_constants_to_optimize = {'k1': (1E-6, 1E-4),
                                        'phi1': (1E-7, 1E-5),
                                        'phi2': (1E-4, 1E-2),
                                        'phi3': (1E-3, 1E-1),
                                        'phi4': (1E-1, 1E-0),
                                        'phi5': (1E-1, 1E-0)}
    
    model.fixed_rate_constants = {
        'k2': 1/65.0e-9,
        'k3': 1e+5,
        'k4': 1e+5,
    }
    
    model.data_to_be_fitted = {
        '[F]': {'x': 'processed_data/time_s',
                'y': 'processed_data/[F-cis]_normalized'},
        '[A-Mono-Trans]' : {'x': 'processed_data/time_s',
                            'y': 'processed_data/[A-trans]_normalized'},
        '[A-Mono]' : {'x': 'processed_data/time_s',
                      'y': 'processed_data/[A-mono]_normalized'},   
    }

    model.initial_conditions = {
        '[F]': 'processed_data/[F-cis]_normalized_initial',
        '[A-Mono-Trans]': 'processed_data/[A-trans]_normalized_initial',
        '[A-Mono]': 'processed_data/[A-mono]_normalized_initial',
    }
    
    model.other_multipliers = {
        'hv1': 1.3E+18,
        'hv2': 1.3E+18,
        'sigma1': 1.15E-17,
        'sigma2': 1.15E-17,
    } 

    model.times = {
        'times': 'processed_data/time_s',
    }

    model.loss_function = square_loss_time_series

    model.optimize()

    model.visualize_optimization_results()

    plt.show()

    

if __name__ == '__main__':
    main()

# Results from optimization (2025-09-11, 11:00):
# k1, phi1, phi2, phi3, phi4, phi5

    # model.rate_constants_to_optimize = {'k1': (0, 1E-3),
    #                                     'phi1': (0, 1),
    #                                     'phi2': (0, 1),
    #                                     'phi3': (0, 1),
    #                                     'phi4': (0, 1),
    #                                     'phi5': (0, 1)}

    # model.fixed_rate_constants = {
    #     'k2': 1/65.0e-9,
    #     'k3': 1e+5,
    #     'k4': 1e+5,
    # }

#  [ 1.348e-05  2.891e-06  1.627e-01  5.356e-01  1.751e-01  3.172e-01]
#  [ 1.400e-05  2.889e-06  5.635e-01  4.620e-01. 4.916e-01  2.790e-03]
#  [ 1.179e-05  3.311e-06  5.901e-01  4.747e-01  4.975e-01  6.571e-01]
#  [ 1.273e-05  2.994e-06  2.744e-01  3.539e-01  2.815e-01  7.267e-01]
#  [ 1.303e-05  3.043e-06  4.020e-01  4.107e-01  1.146e-01  7.597e-01]
#  [ 1.302e-05  3.058e-06  4.314e-01  2.642e-01. 9.687e-01  4.086e-01]
# -------------------------------------------------------------------------
# Results from optimization (2025-09-11, 13:46):
# k1, phi1, phi2, phi3, phi4, phi5

    # model.rate_constants_to_optimize = {'k1': (1E-6, 1E-4),
    #                                     'phi1': (1E-7, 1E-5),
    #                                     'phi2': (1E-4, 1E-2),
    #                                     'phi3': (1E-3, 1E-1),
    #                                     'phi4': (1E-1, 1E-0),
    #                                     'phi5': (1E-1, 1E-0)}
    
    # model.fixed_rate_constants = {
    #     'k2': 1/65.0e-9,
    #     'k3': 1e+5,
    #     'k4': 1e+5,
    # }

# [ 1.437e-05  2.918e-06  6.176e-03  9.993e-02  9.961e-01  9.968e-01]
# [ 1.430e-05  2.874e-06  9.617e-03  9.988e-02  9.992e-01  9.993e-01]
