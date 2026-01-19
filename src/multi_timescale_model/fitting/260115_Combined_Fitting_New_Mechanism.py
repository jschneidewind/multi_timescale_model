import matplotlib.pyplot as plt
import numpy as np
import pprint as pp

from pyKES.database.database_experiments import ExperimentalDataset
from pyKES.utilities.calculate_absorption import calculate_excitations_per_second_multi_competing_fast, calculate_excitations_per_second_multi_competing
from pyKES.fitting_ODE import (Fitting_Model, 
                               square_loss_time_series_normalized,)

from multi_timescale_model.mechanisms import TWO_PHOTON_MECHANISM_WITH_EXCITED_STATES

def pprint_scientific(data, decimals=2):
    """
    Pretty print a dictionary with numeric values formatted in scientific notation.
    
    Args:
        data (dict): Dictionary to print
        decimals (int): Number of decimal places in scientific notation (default: 2)
    """
    formatted = {}
    for k, v in data.items():
        if isinstance(v, (int, float)):
            formatted[k] = f"{v:.{decimals}E}"
        else:
            formatted[k] = v
    pp.pprint(formatted)


def main():
    # reference_concentration = 0.01 # unit: M

    # scaling_factors = {
    #     'M': reference_concentration,
    #     'mM': reference_concentration * 1E3,
    #     'uM': reference_concentration * 1E6,
    # }


    dataset = ExperimentalDataset.load_from_hdf5('data/260115_Combined_O2_NMR_Data.h5')

    model = Fitting_Model(TWO_PHOTON_MECHANISM_WITH_EXCITED_STATES)
    chosen_unit = 'mM' # choose from 'M', 'mM', 'uM'

    PATHLENGTH = 1 # cm

    A_MONO_EXTINCTION_COEFFICIENT = 2000 # M^-1 cm^-1
    B_EXTINCTION_COEFFICIENT = 2000 # M^-1 cm^-1
    A_MONO_TRANS_EXTINCTION_COEFFICIENT = 500 # M^-1 cm^-1

    model.other_multipliers = {
        'pathlength': PATHLENGTH,
        'photon_flux': 'metadata/photon_flux',
        'concentration_unit': f'{chosen_unit}',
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
                                   
    model.experiments = [dataset.experiments['1.0_average'],
                         dataset.experiments['0.75_average'],
                         dataset.experiments['0.5_average'],
                         dataset.experiments['0.375_average'],
                         dataset.experiments['0.25_average'],
                         (dataset.experiments['js_594'], 0.5)]
    


    model.rate_constants_to_optimize = {
        'k3': (1E5, 1E7),    # [A-Mono-excited] > [A-Mono-trans], isomerization
        'k4': (5E7, 5E8),    # [A-Mono-excited] + O2 > [X] **bimolecular**, oxidation
        'k5': (5E7, 1E9),   # [A-Mono-excited] + [A-Mono] > [B], **bimolecular**, [B] formation]
        'k6': (1E4, 1E6),   # [B] > 2 [A-Mono], decay of [B] back to [A-Mono]
        'k8': (5E9, 1E11),   # [B-excited] > [C], [C] formation
        'k11': (5E-5, 5E-4), # [A-Mono-Trans] > [A-Mono], thermal back-isomerization
    }
    
    model.fixed_rate_constants = {
        'k1': 1.,      # placeholder value for hv function terms
        'k2': 1.0E9,   # [A-Mono-excited] > [A-Mono], lifetime 1 ns
        'k7': 1.0E9,   # [B-excited] > [B], lifetime 1 ns
        'k9': 1.0E5,   # [C] > [D] + [F], fast reaction
        'k10': 1.0E5,  # [D] > [F] + [O2], fast reaction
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
    
    model.times = {
        'times': 'processed_data/time_s',
    }

    model.loss_function = square_loss_time_series_normalized

    model.optimize()

    model.visualize_optimization_results()

    #model.add_fit_results_to_database(dataset)

    #dataset.save_to_hdf5('data/260117_Combined_O2_NMR_Data_with_results.h5')

    plt.show()

    # output = {'k11': np.float64(5.977936154584652e-05),
    #             'k3': np.float64(1622912.6415396465),
    #             'k4': np.float64(310211292.22147334),
    #             'k5': np.float64(987134347.9913831),
    #             'k6': np.float64(38160.87311447753),
    #             'k8': np.float64(7671745759.12619)}
    
    # pprint_scientific(output)
    


    

if __name__ == '__main__':
    main()

    ### All fits with extinction coefficient of 500 M^-1 cm^-1 for A-Mono-Trans

    # Results 260115-17:58
    # fun: 0.7324751465572668
    #     Optimized rate constants:
    # {'k11': np.float64(1e-05),
    #  'k3': np.float64(88234.3845107231),
    #  'k4': np.float64(9998580.292441573),
    #  'k5': np.float64(100369581.92590098),
    #  'k6': np.float64(92896.7697586374),
    #  'k8': np.float64(9130781473.667894)}
    # Fixed rate constants:
    # {'k1': 1.0,
    #  'k10': 100000.0,
    #  'k2': 1000000000.0,
    #  'k7': 1000000000.0,
    #  'k9': 100000.0}
         
    # Results 260115-18:04
    # fun: 0.1339539444045836
    #     Optimized rate constants:
    # {'k11': np.float64(8.238991619065118e-05),
    #  'k3': np.float64(428622.6007169721),
    #  'k4': np.float64(43459113.140879214),
    #  'k5': np.float64(99903599.50207429),
    #  'k6': np.float64(28447.37086779783),
    #  'k8': np.float64(20597471842.187435)}
    # Fixed rate constants:
    # {'k1': 1.0,
    #  'k10': 100000.0,
    #  'k2': 1000000000.0,
    #  'k7': 1000000000.0,
    #  'k9': 100000.0}

    # Results 260115-18:08
    # fun: 0.12666635921907737
    #     Optimized rate constants:
    # {'k11': np.float64(9.975703023160753e-05),
    #  'k3': np.float64(762065.5934471837),
    #  'k4': np.float64(70718154.81879155),
    #  'k5': np.float64(316035932.8780005),
    #  'k6': np.float64(57014.3984636085),
    #  'k8': np.float64(53403651042.969635)}
    # Fixed rate constants:
    # {'k1': 1.0,
    #  'k10': 100000.0,
    #  'k2': 1000000000.0,
    #  'k7': 1000000000.0,
    #  'k9': 100000.0}

    # Results 260115-18:12
    # fun: 0.12285614688731548
    #     Optimized rate constants:
    # {'k11': np.float64(0.0001272107482643677),
    #  'k3': np.float64(993128.3465628611),
    #  'k4': np.float64(72795400.28545643),
    #  'k5': np.float64(352828418.74635196),
    #  'k6': np.float64(61925.19751029638),
    #  'k8': np.float64(80909084343.96875)}
    # Fixed rate constants:
    # {'k1': 1.0,
    #  'k10': 100000.0,
    #  'k2': 1000000000.0,
    #  'k7': 1000000000.0,
    #  'k9': 100000.0}

    # Results 260115-18:16
    # fun: 0.11893090627302033
    #     Optimized rate constants:
    # {'k11': np.float64(0.00018448595331375256),
    #  'k3': np.float64(1682761.0999437745),
    #  'k4': np.float64(89462891.92088337),
    #  'k5': np.float64(494921417.97929776),
    #  'k6': np.float64(68892.13766398795),
    #  'k8': np.float64(31197268138.70255)}
    # Fixed rate constants:
    # {'k1': 1.0,
    #  'k10': 100000.0,
    #  'k2': 1000000000.0,
    #  'k7': 1000000000.0,
    #  'k9': 100000.0}

    # Results 260115-18:22
    # fun: 0.11460680364903711
    #     Optimized rate constants:
    # {'k11': np.float64(0.0002725398343386047),
    #  'k3': np.float64(3794799.445858156),
    #  'k4': np.float64(148844291.2222448),
    #  'k5': np.float64(992482205.3393588),
    #  'k6': np.float64(75200.08838846348),
    #  'k8': np.float64(7166729361.891556)}
    # Fixed rate constants:
    # {'k1': 1.0,
    #  'k10': 100000.0,
    #  'k2': 1000000000.0,
    #  'k7': 1000000000.0,
    #  'k9': 100000.0}

    # Results 260116-18:27

    #     model.rate_constants_to_optimize = {
    #     'k3': (1E5, 1E7),    # [A-Mono-excited] > [A-Mono-trans], isomerization
    #     'k4': (5E7, 5E8),    # [A-Mono-excited] + O2 > [X] **bimolecular**, oxidation
    #     'k5': (5E7, 1E9),   # [A-Mono-excited] + [A-Mono] > [B], **bimolecular**, [B] formation]
    #     'k6': (1E4, 1E6),   # [B] > 2 [A-Mono], decay of [B] back to [A-Mono]
    #     'k8': (5E9, 1E11),   # [B-excited] > [C], [C] formation
    #     'k11': (5E-5, 5E-4), # [A-Mono-Trans] > [A-Mono], thermal back-isomerization
    # }


    # 0.1149276160275580
    #     Optimized rate constants:
    # {'k11': np.float64(0.0002588952286706065),
    #  'k3': np.float64(3519559.8758898396),
    #  'k4': np.float64(141944161.14826638),
    #  'k5': np.float64(954556908.9893181),
    #  'k6': np.float64(84763.17036623078),
    #  'k8': np.float64(45513547193.040596)}
    # Fixed rate constants:
    # {'k1': 1.0,
    #  'k10': 100000.0,
    #  'k2': 1000000000.0,
    #  'k7': 1000000000.0,
    #  'k9': 100000.0}

    ### All fits with extinction coefficient of 2000 M^-1 cm^-1 for A-Mono-Trans

    # Results 260117-17:40
    # fun: 0.23899875461449277
    # Optimized rate constants:
    # {'k11': np.float64(5.977936154584652e-05),
    #  'k3': np.float64(1622912.6415396465),
    #  'k4': np.float64(310211292.22147334),
    #  'k5': np.float64(987134347.9913831),
    #  'k6': np.float64(38160.87311447753),
    #  'k8': np.float64(7671745759.12619)}
    # Fixed rate constants:
    # {'k1': 1.0,
    #  'k10': 100000.0,
    #  'k2': 1000000000.0,
    #  'k7': 1000000000.0,
    #  'k9': 100000.0}

    









