import matplotlib.pyplot as plt
import numpy as np

from pyKES.database.database_experiments import ExperimentalDataset
from pyKES.fitting_ODE import Fitting_Model, resolve_experiment_attributes, square_loss_time_series


def main():

    dataset = ExperimentalDataset.load_from_hdf5('data/250910_NMR_Kinetic_Data.h5')

    model = Fitting_Model(['2 [A-Mono] > 2 [F] + [O2], k1',
                           '[A-Mono] > [A-Trans], k2',
                           '[A-Trans] > [A-Mono], k3'])
    
    model.experiments = [dataset.experiments['js_594']]
    
    model.rate_constants_to_optimize = {'k1': (0, 1E-3),
                                        'k2': (0, 1E-3),
                                        'k3': (0, 1E-3)}
    
    model.data_to_be_fitted = {
        '[F]': {'x': 'processed_data/time_s',
                'y': 'processed_data/[F-cis]_normalized'},
        '[A-Trans]' : {'x': 'processed_data/time_s',
                       'y': 'processed_data/[A-trans]_normalized'},
        '[A-Mono]' : {'x': 'processed_data/time_s',
                      'y': 'processed_data/[A-mono]_normalized'},   
    }

    model.initial_conditions = {
        '[F]': 'processed_data/[F-cis]_normalized_initial',
        '[A-Trans]': 'processed_data/[A-trans]_normalized_initial',
        '[A-Mono]': 'processed_data/[A-mono]_normalized_initial',
    }
    
    model.other_multipliers = {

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