import numpy as np
import matplotlib.pyplot as plt

from pyKES.database.database_experiments import ExperimentalDataset
from pyKES.fitting_ODE import Fitting_Model, resolve_experiment_attributes, square_loss_time_series_normalized, square_loss_time_series

def main():
    dataset = ExperimentalDataset.load_from_hdf5('data/251113_Combined_O2_NMR_Data.h5')

    experiment = dataset.experiments['js_594']
    experiment_O2 = dataset.experiments['1.0_average']

    data_to_be_fitted = {
        '[O2]': {
            'x': 'processed_data/time_s',
            'y': 'processed_data/O2_concentration_normalized'
        },
        '[F]': {
            'x': 'processed_data/time_s',
            'y': 'processed_data/[F-cis]_normalized'
        },
        '[A-Mono-Trans]' : {
            'x': 'processed_data/time_s',
            'y': 'processed_data/[A-trans]_normalized'
        },
        '[A-Mono]' : {
            'x': 'processed_data/time_s',
            'y': 'processed_data/[A-mono]_normalized'
        },  
    }

    initial_conditions = {
        '[A-Mono]': 1.0,
        '[F]': 'processed_data/[F-cis]_normalized_initial',
        '[A-Mono-Trans]': 'processed_data/[A-trans]_normalized_initial',
    }

    # data_to_be_fitted = {
    #     '[O2]': {
    #         'x': 'processed_data/time_s',
    #         'y': 'processed_data/O2_concentration_normalized'
    #     },
    # }

    print(resolve_experiment_attributes(initial_conditions, experiment_O2, mode = 'semi_strict'))

def testing_loss_function():

    x = np.linspace(0, 100, 1000)

    model_data = 0.002 * x

    experimental_data = {'y': 0.003 * x}

    loss_normalized, model_data = square_loss_time_series_normalized(model_data, experimental_data)
    loss, model_data = square_loss_time_series(model_data, experimental_data)

    print('Not normalized', loss)
    print('Normalized', loss_normalized)

    plt.plot(model_data, label = 'model')
    plt.plot(experimental_data['y'], label = 'experimental')

    plt.legend()
    plt.show()




if __name__ == '__main__':
    #main()
    testing_loss_function()
