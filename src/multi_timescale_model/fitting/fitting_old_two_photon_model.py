import matplotlib.pyplot as plt
import numpy as np

from pyKES.database.database_experiments import ExperimentalDataset
from pyKES.fitting_ODE import Fitting_Model, resolve_experiment_attributes, square_loss_time_series


def main():

    dataset = ExperimentalDataset.load_from_hdf5('data/250814_liquid_phase_O2.h5')

    model = Fitting_Model(['[A] > [B], k1 ; hv1, sigma1',
                           '[B] > [A], k2',
                           '[B] > [O2], k3 ; hv1, sigma1',
                           '[O2] > [X], k4 ; hv1, sigma1'])
    
    model.experiments = [dataset.experiments['1.0_average'],
                         dataset.experiments['0.75_average'],
                         dataset.experiments['0.5_average'],
                         dataset.experiments['0.375_average'],
                         (dataset.experiments['0.25_average'], 1.25)]
    
    model.rate_constants_to_optimize = {'k1': (0, 1),
                                        'k2': (1E+6, 1E+8),
                                        'k3': (0, 1),
                                        'k4': (0, 1)}
    
    model.data_to_be_fitted = {
        '[O2]': {'x': 'processed_data/time_s',
                 'y': 'processed_data/O2_concentration_normalized'}
    }

    model.initial_conditions = {
        '[A]': 1.0
    }
    
    model.other_multipliers = {
        'hv1': 'metadata/photon_flux',
        'sigma1': 1.15E-17 # Taken from EES 2021, corresponds to 3000 M^-1 cm^-1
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