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

    dataset = ExperimentalDataset.load_from_hdf5('data/260115_Combined_O2_NMR_Data.h5')

    model = Fitting_Model(TWO_PHOTON_MECHANISM)

    chosen_unit = 'mM' # choose from 'M', 'mM', 'uM'

    reference_concentration = 0.01 # unit: M

    scaling_factors = {
        'M': reference_concentration,
        'mM': reference_concentration * 1E3,
        'uM': reference_concentration * 1E6,
    }
                                            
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

    model.data_to_be_fitted = {
        '[O2]': {
            'x': 'processed_data/time_s',
            'y': f'processed_data/O2_concentration_{chosen_unit}'
        },
        '[F]': {
            'x': 'processed_data/time_s',
            'y': f'processed_data/[F-cis]_{chosen_unit}'
        },
        '[A-Mono-Trans]' : {
            'x': 'processed_data/time_s',
            'y': f'processed_data/[A-trans]_{chosen_unit}'
        },
        '[A-Mono]' : {
            'x': 'processed_data/time_s',
            'y': f'processed_data/[A-mono]_{chosen_unit}'
        },  
    }

    model.initial_conditions = {
        '[A-Mono]': f'processed_data/[A-mono]_{chosen_unit}_initial', 
        '[F]': f'processed_data/[F-cis]_{chosen_unit}_initial',
        '[A-Mono-Trans]': f'processed_data/[A-trans]_{chosen_unit}_initial',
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

    model.optimize()

    model.visualize_optimization_results()

    plt.show()

    

if __name__ == '__main__':
    main()

    # Result 260115-14:59
    # Unit: mM
    # fun: 0.14370756076911645
    #     Optimized rate constants:
    # {'k1': np.float64(8.696433317704832e-06),
    #  'phi1': np.float64(1.8790947499955587e-06),
    #  'phi2': np.float64(0.0008137046595620516),
    #  'phi3': np.float64(0.030537079621571057),
    #  'phi4': np.float64(0.5627831416491764),
    #  'phi5': np.float64(0.34558610714055793)}
    # Fixed rate constants:
    # {'k2': 15384615.384615384, 'k3': 100000.0, 'k4': 100000.0}



