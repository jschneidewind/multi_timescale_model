import numpy as np
import pprint as pp
import matplotlib.pyplot as plt

from pyKES.database.database_experiments import ExperimentalDataset
from pyKES.reaction_model import Reaction_Model
from pyKES.utilities.resolve_attributes import resolve_experiment_attributes
from pyKES.utilities.calculate_absorption import calculate_excitations_per_second_multi_competing_fast

def main():

    dataset = ExperimentalDataset.load_from_hdf5('data/260115_Combined_O2_NMR_Data_with_results.h5')
    fitting_model_parameters = dataset.processing_parameters['fitting_model']
    reference_experiment = dataset.experiments['js_594']

    rate_constants = fitting_model_parameters['optimized_rate_constants'] | fitting_model_parameters['fixed_rate_constants']

    initial_conditions = resolve_experiment_attributes(
        fitting_model_parameters['initial_conditions'], 
        reference_experiment, 
        mode = 'permissive')
    
    other_multipliers = resolve_experiment_attributes(
        fitting_model_parameters['other_multipliers'], 
        reference_experiment, 
        mode = 'permissive')
    
    other_multipliers['hv_functionA']['function'] = calculate_excitations_per_second_multi_competing_fast
    other_multipliers['hv_functionB']['function'] = calculate_excitations_per_second_multi_competing_fast
    #other_multipliers['A_Mono_Trans_extinction_coefficient'] = 2000 # M^-1 cm^-1

    # times = resolve_experiment_attributes(
    #     fitting_model_parameters['times'],
    #     reference_experiment,
    # )

    absorbing_species = {'[A-Mono]': {
                                'excited_name': '[A-Mono-excited]',
                                'extinction_coefficient': other_multipliers['A_Mono_extinction_coefficient'],
                                },
                         '[B]': {
                                'excited_name': '[B-excited]',
                                'extinction_coefficient': other_multipliers['B_extinction_coefficient'],
                            },
                        '[A-Mono-Trans]': {
                                'excited_name': '[A-Mono-Trans-excited]',
                                'extinction_coefficient': other_multipliers['A_Mono_Trans_extinction_coefficient'],
                            }}

    times = np.linspace(0, 170000, 10000)

    model = Reaction_Model(
        reaction_network = fitting_model_parameters['reaction_network'],
        rate_constants = rate_constants,
        initial_conditions = initial_conditions,
        times = times,
        other_multipliers = other_multipliers,
    )

    model.solve_ode()
    model.calculate_reaction_network_propopagation(
        timepoint = 1000,
        absorbing_species_with_extinction_coefficients = absorbing_species,
        photon_flux = other_multipliers['photon_flux'],
        pathlength = other_multipliers['pathlength'],
        concentration_unit = other_multipliers['concentration_unit'],
        )
    
    
    fig, ax = plt.subplots(figsize = (15, 6))

    #model.plot_solution(ax = ax)
    model.plot_reaction_network_propagation(ax = ax,
                                            fanning_factor = 1.0, 
                                            assumed_branching_degree= 1.4, 
                                            label_offset = 0.35,
                                            label_fontsize = 10,
                                            excluded_nodes= ['[A-Mono-Trans-excited]~terminal',
                                                             'Transmitted~terminal'],
                                            excluded_links= [('[A-Mono-Trans]~3/1', '[A-Mono]~1/0')],
                                            backward_link_kwargs={'curvature': 1.2, 'bulge': 1.6},)
    #pp.pprint(model.transformed_propagation_data)
    pp.pprint(model.propagation_results)


    #fig.savefig('figures/260118_Sankey.pdf', bbox_inches = 'tight')

    experimental_data = dataset.experiments['js_594'].processed_data
    # ax.plot(experimental_data['time_s'], experimental_data['[A-trans]_mM'], 'o', label = '[A-Trans] data')
    # ax.plot(experimental_data['time_s'], experimental_data['[F-cis]_mM'], 'o', label = '[F-cis] data')
    # ax.plot(experimental_data['time_s'], experimental_data['[A-mono]_mM'], 'o', label = '[A-Mono] data')

 





    plt.show()






if __name__ == '__main__':
    main()